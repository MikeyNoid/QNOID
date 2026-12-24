"""SmartSelect v0.4.0 existing-job recovery.

Retrieves existing jobs only.
No sampler, submission or automatic retry operations.
"""

import hashlib

from qiskit_ibm_runtime import QiskitRuntimeService

import smartselect_v040_storage as storage
import smartselect_v040_bound_storage as bound
import smartselect_v040_presubmission as pre
import smartselect_v040_hardware_session as hardware
import smartselect_v040_session as session
import smartselect_v040_compatibility as compatibility
import smartselect_v040_results as results

from smartselect_v040_core import require
from smartselect_v040_execution import valid_job_id
from smartselect_v040_execution_storage import (
    execution_write,
    execution_read_verified,
)


def digest(payload):
    return hashlib.sha256(payload).hexdigest()


def retrieve_existing_job(
    service,
    backend,
    instance,
    job_id,
):

    require(
        type(service) is QiskitRuntimeService,
        "Unexpected IBM service type",
    )

    hardware.validate_backend_binding(
        service, backend, instance
    )

    require(
        valid_job_id(job_id),
        "Invalid trusted job identifier",
    )

    job = service.job(job_id)

    require(
        job.job_id() == job_id,
        "Recovered job identifier mismatch",
    )

    recovered_backend = job.backend()

    hardware.validate_backend_binding(
        service, recovered_backend, instance
    )

    require(
        recovered_backend.name == backend.name,
        "Recovered job backend mismatch",
    )

    return job


def collect_existing_results(
    root,
    service,
    backend,
    instance,
    expected_software,
    expected_trust_hash,
    expected_descriptor_hash,
    trusted_session_reference,
    trusted_job_reference,
):

    storage.checked_directory(root)

    workspace = root / "experiment_012_hardware"
    execution = workspace / "execution"

    loaded = pre.load_verified_preview(
        workspace / "evidence",
        workspace / "TRUST.json",
        expected_trust_hash,
        root,
        expected_software,
    )

    descriptor = loaded["descriptor"]
    plan = loaded["plan"]

    require(
        loaded["descriptor_sha256"]
        == expected_descriptor_hash,
        "Trusted descriptor mismatch",
    )

    require(
        loaded["trust_sha256"]
        == expected_trust_hash,
        "Trusted evidence mismatch",
    )

    require(
        session.validate_exact_plan(plan)
        == descriptor["plan_sha256"],
        "Recovered preview fingerprint mismatch",
    )

    recovered = bound.recover_bound_job(
        workspace,
        descriptor,
        expected_trust_hash,
        trusted_session_reference,
        trusted_job_reference,
    )

    require(
        recovered["instance"] == instance,
        "Recovered session instance mismatch",
    )

    job_id = recovered["job_id"]

    job = retrieve_existing_job(
        service, backend, instance, job_id
    )

    require(
        job.status() == "DONE",
        "Existing job is not complete",
    )

    adapted = compatibility.adapt_submission_records(
        plan["submission_records"],
        plan["submission_sha256"],
    )

    processed = results.process_experiment_results(
        job.result(),
        adapted,
    )

    require(
        processed["circuit_count"] == 45
        and processed["total_shots"] == 45000,
        "Recovered result dimensions mismatch",
    )

    record = {
        "schema": "qnoid-hardware-results-v2",
        "experiment": "012",
        "backend": "ibm_fez",
        "job_id": job_id,
        "descriptor_sha256": expected_descriptor_hash,
        "trust_sha256": expected_trust_hash,
        "job_record_sha256":
            recovered["job_sha256"],
        "session_sha256":
            recovered["session_sha256"],
        "intent_sha256":
            recovered["intent_sha256"],
        "instance":
            recovered["instance"],
        "submission_sha256": plan["submission_sha256"],
        "results": processed,
    }

    payload = storage.canonical_json(record)

    reference = execution_write(
        execution,
        "RESULTS.json",
        payload,
    )

    execution_read_verified(
        execution,
        "RESULTS.json",
        reference["bytes"],
        reference["sha256"],
    )

    return {
        "job_id": job_id,
        "results_reference": reference,
        "circuit_count": 45,
        "total_shots": 45000,
    }
