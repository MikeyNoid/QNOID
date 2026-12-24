"""SmartSelect v0.4.0 session-bound execution evidence.

Canonical record construction and verification.
No IBM connection or hardware submission operations.
"""

import hashlib

import smartselect_v040_storage as storage
import smartselect_v040_submission_state as state
import smartselect_v040_session_record as records

from smartselect_v040_core import require
from smartselect_v040_execution import valid_job_id

canonical = storage.canonical_json


def digest(payload):
    return hashlib.sha256(payload).hexdigest()


def validate_session_reference(reference):

    require(
        type(reference) is dict
        and set(reference)
        == {"filename", "bytes", "sha256"},
        "Invalid session reference structure",
    )

    require(
        reference["filename"] == "SESSION.json"
        and type(reference["bytes"]) is int
        and 0 < reference["bytes"]
            <= records.MAX_SESSION_BYTES
        and storage.valid_hash(reference["sha256"]),
        "Invalid session reference",
    )

    return True


def bound_intent_record(
    descriptor,
    trust_hash,
    session_reference,
    session_record,
):

    validate_session_reference(session_reference)

    require(
        type(session_record) is dict
        and "session_metadata" in session_record,
        "Invalid session record",
    )

    rebuilt = records.build_session_record(
        descriptor,
        trust_hash,
        session_record["session_metadata"],
    )

    payload = canonical(session_record)

    require(
        canonical(rebuilt) == payload,
        "Session record binding mismatch",
    )

    require(
        len(payload) == session_reference["bytes"]
        and digest(payload)
            == session_reference["sha256"],
        "Session reference fingerprint mismatch",
    )

    intent = state.intent_record(
        descriptor, trust_hash
    )

    intent["schema"] = (
        "qnoid-hardware-submission-intent-v2"
    )

    intent["session_sha256"] = (
        session_reference["sha256"]
    )

    intent["session_bytes"] = (
        session_reference["bytes"]
    )

    return intent


def bound_job_record(
    descriptor,
    trust_hash,
    session_reference,
    session_record,
    job_id,
):

    require(
        valid_job_id(job_id),
        "Invalid job identifier",
    )

    intent = bound_intent_record(
        descriptor,
        trust_hash,
        session_reference,
        session_record,
    )

    job = state.job_record(
        descriptor,
        trust_hash,
        job_id,
    )

    job["schema"] = (
        "qnoid-hardware-job-record-v2"
    )

    job["intent_sha256"] = digest(
        canonical(intent)
    )

    job["session_sha256"] = (
        session_reference["sha256"]
    )

    return job


def verify_bound_records(
    descriptor,
    trust_hash,
    session_reference,
    session_record,
    intent,
    job,
    expected_job_hash,
):

    require(
        storage.valid_hash(expected_job_hash),
        "Invalid trusted job fingerprint",
    )

    expected_intent = bound_intent_record(
        descriptor,
        trust_hash,
        session_reference,
        session_record,
    )

    require(
        type(intent) is dict
        and canonical(intent)
            == canonical(expected_intent),
        "Session-bound intent mismatch",
    )

    require(
        type(job) is dict
        and valid_job_id(job.get("job_id")),
        "Invalid session-bound job record",
    )

    expected_job = bound_job_record(
        descriptor,
        trust_hash,
        session_reference,
        session_record,
        job["job_id"],
    )

    require(
        canonical(job) == canonical(expected_job),
        "Session-bound job mismatch",
    )

    require(
        digest(canonical(job)) == expected_job_hash,
        "Trusted job fingerprint mismatch",
    )

    return job["job_id"]
