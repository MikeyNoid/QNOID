"""SmartSelect v0.4.0 hardware session integration.

Calibration retrieval and session validation only.
No hardware submission operations.
"""

import time

from datetime import datetime, timezone

from qiskit_ibm_runtime import QiskitRuntimeService
from qiskit_ibm_runtime.ibm_backend import IBMBackend

import smartselect_v040_session as session
import smartselect_v040_presubmission as pre

from smartselect_v040_core import require


def validate_backend_binding(service, backend, instance):

    require(
        type(service) is QiskitRuntimeService,
        "Unexpected IBM service type",
    )

    require(
        type(backend) is IBMBackend,
        "Unexpected IBM backend type",
    )

    require(
        backend.name == "ibm_fez",
        "Unexpected backend name",
    )

    require(
        getattr(backend, "_service", None) is service,
        "Backend service identity mismatch",
    )

    require(
        type(instance) is str
        and bool(instance)
        and instance == instance.strip(),
        "Invalid requested instance",
    )

    require(
        getattr(backend, "_instance", None) == instance,
        "Backend instance mismatch",
    )

    require(
        getattr(backend, "_is_mock", None) is False,
        "Mock or unidentified backend rejected",
    )

    require(
        backend.configuration().simulator is False,
        "Simulator backend rejected",
    )

    return True


def capture_calibration(service, backend, instance):

    validate_backend_binding(
        service, backend, instance
    )

    status = backend.status()

    require(
        status.operational is True
        and status.status_msg == "active",
        "Backend is not active",
    )

    started = time.monotonic()

    calibration = pre.refresh_calibration(
        backend
    )

    properties = backend.properties()

    require(
        properties is not None,
        "Calibration properties unavailable",
    )

    require(
        properties.backend_name == backend.name,
        "Calibration backend mismatch",
    )

    calibrated = properties.last_update_date
    retrieved = datetime.now(timezone.utc)

    session.utc_timestamp(calibrated)

    require(
        calibrated <= retrieved,
        "Calibration timestamp is in the future",
    )

    session.verify_elapsed(
        started, time.monotonic()
    )

    return {
        "calibration": calibration,
        "calibration_timestamp": calibrated,
        "retrieved_timestamp": retrieved,
        "started": started,
    }


def bind_verified_preview(
    service,
    backend,
    instance,
    loaded,
    capture,
):

    validate_backend_binding(
        service, backend, instance
    )

    require(
        loaded["hardware_authorized"] is False,
        "Unexpected preview authorization state",
    )

    plan = loaded["plan"]
    descriptor = loaded["descriptor"]

    require(
        session.validate_exact_plan(plan)
        == descriptor["plan_sha256"],
        "Exact preview fingerprint mismatch",
    )

    require(
        session.validate_descriptor(descriptor)
        == loaded["descriptor_sha256"],
        "Descriptor fingerprint mismatch",
    )

    require(
        plan["calibration_sha256"]
        == descriptor["calibration_sha256"],
        "Descriptor calibration mismatch",
    )

    require(
        capture["calibration"]["sha256"]
        == plan["calibration_sha256"],
        "Captured calibration fingerprint mismatch",
    )

    pre.verify_calibration_snapshot(
        plan["calibration_snapshot"],
        plan["calibration_sha256"],
        capture["calibration"]["snapshot"],
    )

    metadata = session.session_metadata(
        descriptor,
        loaded["trust_sha256"],
        instance,
        capture["calibration_timestamp"],
        capture["retrieved_timestamp"],
    )

    binding = session.LocalSessionBinding(
        service,
        backend,
        metadata,
        capture["started"],
    )

    binding.verify(
        service, backend, metadata
    )

    return metadata, binding
