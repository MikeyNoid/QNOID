"""SmartSelect v0.4.0 local session safeguards.

No IBM connections or hardware submission operations.
"""

import hashlib
import math
import time

from datetime import datetime, timezone

from smartselect_v040_core import require
from smartselect_v040_storage import canonical_json
from smartselect_v040_evidence_authorization import valid_hash
from smartselect_v040_submission_state import validate_preview_boundary
from smartselect_v040_hardware_descriptor import validate_descriptor

MAX_REFRESH_AGE_SECONDS = 300

PLAN_FIELDS = frozenset({
    "schema",
    "experiment",
    "execution_mode",
    "backend",
    "hardware_authorized",
    "calibration_snapshot",
    "calibration_sha256",
    "ranked_chain_count",
    "groups",
    "named_group_overlaps",
    "submission_records",
    "submission_sha256",
    "semantic_inventory",
    "semantic_inventory_sha256",
    "binary_inventory",
    "binary_inventory_sha256",
    "total_artifact_bytes",
    "circuit_count",
    "shots_per_circuit",
    "total_planned_shots",
})


def digest(payload):
    return hashlib.sha256(payload).hexdigest()


def validate_exact_plan(plan):

    validate_preview_boundary(plan)

    require(
        set(plan) == PLAN_FIELDS,
        "Unexpected preview plan fields",
    )

    for field, value in (
        ("calibration_sha256", plan["calibration_snapshot"]),
        ("submission_sha256", plan["submission_records"]),
        ("semantic_inventory_sha256", plan["semantic_inventory"]),
        ("binary_inventory_sha256", plan["binary_inventory"]),
    ):

        require(
            valid_hash(plan[field])
            and digest(canonical_json(value)) == plan[field],
            f"Invalid preview binding: {field}",
        )

    return digest(canonical_json(plan))


def utc_timestamp(value):

    require(
        isinstance(value, datetime)
        and value.tzinfo is not None
        and value.utcoffset() is not None,
        "Timezone-aware timestamp required",
    )

    return value.astimezone(timezone.utc).isoformat()


def verify_elapsed(started, current):

    require(
        type(started) in (int, float)
        and type(current) in (int, float)
        and math.isfinite(started)
        and math.isfinite(current),
        "Invalid monotonic timestamps",
    )

    elapsed = current - started

    require(
        0 <= elapsed <= MAX_REFRESH_AGE_SECONDS,
        "Calibration retrieval freshness window exceeded",
    )

    return elapsed


def session_metadata(
    descriptor,
    trust_hash,
    instance,
    calibration_timestamp,
    retrieved_timestamp,
):

    descriptor_hash = validate_descriptor(descriptor)

    require(
        valid_hash(trust_hash),
        "Invalid external trust fingerprint",
    )

    require(
        type(instance) is str
        and bool(instance)
        and instance == instance.strip()
        and len(instance) <= 1024
        and all(
            char.isprintable()
            for char in instance
        ),
        "Invalid instance identifier",
    )

    calibrated = utc_timestamp(
        calibration_timestamp
    )

    retrieved = utc_timestamp(
        retrieved_timestamp
    )

    require(
        calibration_timestamp <= retrieved_timestamp,
        "Calibration timestamp is in the future",
    )

    return {
        "schema": "qnoid-hardware-session-metadata-v1",
        "experiment": "012",
        "backend": "ibm_fez",
        "instance": instance,
        "descriptor_sha256": descriptor_hash,
        "trust_sha256": trust_hash,
        "calibration_sha256": descriptor["calibration_sha256"],
        "calibration_timestamp_utc": calibrated,
        "retrieved_timestamp_utc": retrieved,
        "hardware_authorized": False,
    }


class LocalSessionBinding:

    def __init__(
        self,
        service,
        backend,
        metadata,
        started,
    ):

        require(
            service is not None
            and backend is not None,
            "Missing session objects",
        )

        require(
            type(metadata) is dict
            and metadata.get("hardware_authorized") is False,
            "Invalid session metadata",
        )

        verify_elapsed(started, started)

        self._service = service
        self._backend = backend
        self._metadata = canonical_json(metadata)
        self._started = started

    def verify(
        self,
        service,
        backend,
        metadata,
        current=None,
    ):

        require(
            service is self._service,
            "Service session identity mismatch",
        )

        require(
            backend is self._backend,
            "Backend session identity mismatch",
        )

        require(
            canonical_json(metadata) == self._metadata,
            "Session metadata changed",
        )

        if current is None:
            current = time.monotonic()

        return verify_elapsed(
            self._started,
            current,
        )
