"""SmartSelect v0.4.0 submission state safeguards.

Offline state management only.
No IBM service, sampler or hardware submission calls.
"""

import hashlib
import hmac

from smartselect_v040_core import require
from smartselect_v040_storage import canonical_json as canonical
from smartselect_v040_storage import checked_directory
from smartselect_v040_hardware_descriptor import validate_descriptor
from smartselect_v040_evidence_authorization import valid_hash
from smartselect_v040_execution import valid_job_id

from smartselect_v040_execution_storage import (
    execution_write,
    execution_read_verified,
)

from smartselect_v040_bundle import strict_json


def digest(payload):
    return hashlib.sha256(payload).hexdigest()


def submission_challenge(descriptor, trust_hash):

    require(
        valid_hash(trust_hash),
        "Invalid external trust fingerprint",
    )

    return (
        "SUBMIT HARDWARE 012 ibm_fez 45000 "
        + validate_descriptor(descriptor)
        + " "
        + trust_hash
    )


def verify_submission_confirmation(
    descriptor,
    expected_descriptor_hash,
    trust_hash,
    confirmation,
):

    require(
        valid_hash(expected_descriptor_hash),
        "Invalid trusted descriptor fingerprint",
    )

    require(
        hmac.compare_digest(
            validate_descriptor(descriptor),
            expected_descriptor_hash,
        ),
        "Trusted descriptor mismatch",
    )

    require(
        type(confirmation) is str
        and confirmation.isascii(),
        "Invalid submission confirmation",
    )

    require(
        hmac.compare_digest(
            confirmation,
            submission_challenge(
                descriptor, trust_hash
            ),
        ),
        "Explicit submission confirmation required",
    )


def validate_preview_boundary(plan):

    require(
        type(plan) is dict,
        "Invalid preview plan",
    )

    require(
        "test_fixture" not in plan,
        "Artificial test fixture rejected",
    )

    require(
        plan.get("schema")
        == "qnoid-hardware-preview-evidence-v1"
        and plan.get("execution_mode")
        == "hardware_preview"
        and plan.get("backend") == "ibm_fez"
        and plan.get("experiment") == "012"
        and plan.get("hardware_authorized") is False,
        "Invalid hardware preview boundary",
    )

    for name, expected in (
        ("circuit_count", 45),
        ("shots_per_circuit", 1000),
        ("total_planned_shots", 45000),
    ):

        require(
            type(plan.get(name)) is int
            and plan[name] == expected,
            "Invalid preview dimensions",
        )


def intent_record(descriptor, trust_hash):

    descriptor_hash = validate_descriptor(
        descriptor
    )

    require(
        valid_hash(trust_hash),
        "Invalid trust fingerprint",
    )

    return {
        "schema": "qnoid-hardware-submission-intent-v1",
        "experiment": "012",
        "backend": "ibm_fez",
        "descriptor_sha256": descriptor_hash,
        "trust_sha256": trust_hash,
        "plan_sha256": descriptor["plan_sha256"],
        "manifest_sha256": descriptor["manifest_sha256"],
        "calibration_sha256": descriptor["calibration_sha256"],
        "circuit_count": 45,
        "shots_per_circuit": 1000,
        "total_shots": 45000,
        "state": "submission_intent_recorded",
    }


def persist_intent(
    directory,
    descriptor,
    expected_descriptor_hash,
    trust_hash,
    confirmation,
    plan,
):

    verify_submission_confirmation(
        descriptor,
        expected_descriptor_hash,
        trust_hash,
        confirmation,
    )

    validate_preview_boundary(plan)

    require(
        digest(canonical(plan))
        == descriptor["plan_sha256"],
        "Preview plan fingerprint mismatch",
    )

    require(
        plan.get("calibration_sha256")
        == descriptor["calibration_sha256"],
        "Preview calibration binding mismatch",
    )

    checked_directory(directory)

    require(
        not any(directory.iterdir()),
        "Existing execution state; retry blocked",
    )

    payload = canonical(
        intent_record(descriptor, trust_hash)
    )

    reference = execution_write(
        directory,
        "SUBMISSION_INTENT.json",
        payload,
    )

    execution_read_verified(
        directory,
        "SUBMISSION_INTENT.json",
        reference["bytes"],
        reference["sha256"],
    )

    return reference


def job_record(descriptor, trust_hash, job_id):

    require(
        valid_job_id(job_id),
        "Invalid job identifier",
    )

    return {
        "schema": "qnoid-hardware-job-record-v1",
        "experiment": "012",
        "backend": "ibm_fez",
        "descriptor_sha256":
            validate_descriptor(descriptor),
        "intent_sha256":
            digest(canonical(
                intent_record(descriptor, trust_hash)
            )),
        "job_id": job_id,
        "state": "job_identifier_recorded",
    }


def persist_job(
    directory,
    descriptor,
    trust_hash,
    job_id,
):

    checked_directory(directory)

    require(
        {p.name for p in directory.iterdir()}
        == {"SUBMISSION_INTENT.json"},
        "Unexpected execution state",
    )

    intent = canonical(
        intent_record(descriptor, trust_hash)
    )

    execution_read_verified(
        directory,
        "SUBMISSION_INTENT.json",
        len(intent),
        digest(intent),
    )

    payload = canonical(
        job_record(descriptor, trust_hash, job_id)
    )

    return execution_write(
        directory,
        "JOB.json",
        payload,
    )


def recovery_job_id(
    directory,
    descriptor,
    trust_hash,
    trusted_job_reference,
):

    checked_directory(directory)

    require(
        {p.name for p in directory.iterdir()}
        == {"SUBMISSION_INTENT.json", "JOB.json"},
        "Incomplete or unexpected execution state",
    )

    intent = canonical(
        intent_record(descriptor, trust_hash)
    )

    execution_read_verified(
        directory,
        "SUBMISSION_INTENT.json",
        len(intent),
        digest(intent),
    )

    require(
        type(trusted_job_reference) is dict
        and set(trusted_job_reference)
        == {"filename", "bytes", "sha256"}
        and trusted_job_reference["filename"]
        == "JOB.json",
        "Invalid trusted job reference",
    )

    payload = execution_read_verified(
        directory,
        "JOB.json",
        trusted_job_reference["bytes"],
        trusted_job_reference["sha256"],
    )

    record = strict_json(payload)

    require(
        type(record) is dict
        and valid_job_id(record.get("job_id")),
        "Invalid stored job identifier",
    )

    require(
        payload == canonical(
            job_record(
                descriptor,
                trust_hash,
                record["job_id"],
            )
        ),
        "Stored job binding mismatch",
    )

    return record["job_id"]
