"""SmartSelect v0.4.0 session-bound execution storage.

Version-two submission and recovery evidence.
No IBM service or hardware submission operations.
"""

import hashlib

import smartselect_v040_storage as storage
import smartselect_v040_session as session
import smartselect_v040_session_record as records
import smartselect_v040_submission_state as state
import smartselect_v040_execution_binding as binding

from smartselect_v040_core import require
from smartselect_v040_bundle import strict_json
from smartselect_v040_execution_storage import (
    execution_write,
    execution_read_verified,
)

canonical = storage.canonical_json


def digest(payload):
    return hashlib.sha256(payload).hexdigest()


def load_bound_session(
    workspace,
    descriptor,
    trust_hash,
    session_reference,
):

    binding.validate_session_reference(
        session_reference
    )

    record = records.read_session_record(
        workspace,
        session_reference["sha256"],
        descriptor,
        trust_hash,
    )

    binding.bound_intent_record(
        descriptor,
        trust_hash,
        session_reference,
        record,
    )

    return record


def persist_bound_intent(
    workspace,
    descriptor,
    expected_descriptor_hash,
    trust_hash,
    confirmation,
    plan,
    session_reference,
):

    state.verify_submission_confirmation(
        descriptor,
        expected_descriptor_hash,
        trust_hash,
        confirmation,
    )

    require(
        session.validate_exact_plan(plan)
        == descriptor["plan_sha256"],
        "Preview plan fingerprint mismatch",
    )

    require(
        plan["calibration_sha256"]
        == descriptor["calibration_sha256"],
        "Preview calibration binding mismatch",
    )

    record = load_bound_session(
        workspace,
        descriptor,
        trust_hash,
        session_reference,
    )

    execution = workspace / "execution"

    storage.checked_directory(execution)

    require(
        not any(execution.iterdir()),
        "Existing execution state; retry blocked",
    )

    intent = binding.bound_intent_record(
        descriptor,
        trust_hash,
        session_reference,
        record,
    )

    return execution_write(
        execution,
        "SUBMISSION_INTENT.json",
        canonical(intent),
    )


def persist_bound_job(
    workspace,
    descriptor,
    trust_hash,
    session_reference,
    job_id,
):

    record = load_bound_session(
        workspace,
        descriptor,
        trust_hash,
        session_reference,
    )

    execution = workspace / "execution"

    storage.checked_directory(execution)

    require(
        {path.name for path in execution.iterdir()}
        == {"SUBMISSION_INTENT.json"},
        "Unexpected execution state",
    )

    intent = canonical(
        binding.bound_intent_record(
            descriptor,
            trust_hash,
            session_reference,
            record,
        )
    )

    execution_read_verified(
        execution,
        "SUBMISSION_INTENT.json",
        len(intent),
        digest(intent),
    )

    job = binding.bound_job_record(
        descriptor,
        trust_hash,
        session_reference,
        record,
        job_id,
    )

    return execution_write(
        execution,
        "JOB.json",
        canonical(job),
    )


def recover_bound_job(
    workspace,
    descriptor,
    trust_hash,
    session_reference,
    trusted_job_reference,
):

    record = load_bound_session(
        workspace,
        descriptor,
        trust_hash,
        session_reference,
    )

    execution = workspace / "execution"

    storage.checked_directory(execution)

    require(
        {path.name for path in execution.iterdir()}
        == {"SUBMISSION_INTENT.json", "JOB.json"},
        "Incomplete or unexpected execution state",
    )

    require(
        type(trusted_job_reference) is dict
        and set(trusted_job_reference)
        == {"filename", "bytes", "sha256"}
        and trusted_job_reference["filename"]
        == "JOB.json",
        "Invalid trusted job reference",
    )

    expected_intent = canonical(
        binding.bound_intent_record(
            descriptor,
            trust_hash,
            session_reference,
            record,
        )
    )

    intent = strict_json(
        execution_read_verified(
            execution,
            "SUBMISSION_INTENT.json",
            len(expected_intent),
            digest(expected_intent),
        )
    )

    job = strict_json(
        execution_read_verified(
            execution,
            "JOB.json",
            trusted_job_reference["bytes"],
            trusted_job_reference["sha256"],
        )
    )

    job_id = binding.verify_bound_records(
        descriptor,
        trust_hash,
        session_reference,
        record,
        intent,
        job,
        trusted_job_reference["sha256"],
    )

    return {
        "job_id": job_id,
        "instance": record["session_metadata"]["instance"],
        "session_sha256": session_reference["sha256"],
        "intent_sha256": digest(expected_intent),
        "job_sha256": trusted_job_reference["sha256"],
    }
