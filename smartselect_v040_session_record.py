"""SmartSelect v0.4.0 durable session evidence.

Local metadata storage and explicit sampler options.
No IBM connection or hardware submission operations.
"""

import hashlib
import os

from datetime import datetime

from qiskit_ibm_runtime.options_models.sampler import SamplerOptions

import smartselect_v040_storage as storage
import smartselect_v040_session as session

from smartselect_v040_core import require
from smartselect_v040_bundle import strict_json

MAX_SESSION_BYTES = 65536


def digest(payload):
    return hashlib.sha256(payload).hexdigest()


def sampler_configuration(descriptor_hash):

    require(
        storage.valid_hash(descriptor_hash),
        "Invalid sampler descriptor fingerprint",
    )

    return {
        "default_shots": 1000,
        "dynamical_decoupling": {
            "enable": False,
        },
        "twirling": {
            "enable_gates": False,
            "enable_measure": False,
        },
        "environment": {
            "job_tags": [
                "qnoid",
                "smartselect-v040",
                "experiment-012",
                "qnoid-" + descriptor_hash,
            ],
        },
    }


def build_sampler_options(descriptor_hash):

    config = sampler_configuration(
        descriptor_hash
    )

    options = SamplerOptions(**config)

    require(
        options.default_shots == 1000
        and options.dynamical_decoupling.enable is False
        and options.twirling.enable_gates is False
        and options.twirling.enable_measure is False
        and list(options.environment.job_tags)
            == config["environment"]["job_tags"],
        "Sampler configuration mismatch",
    )

    return options


def build_session_record(
    descriptor,
    trust_hash,
    metadata,
):

    require(
        type(metadata) is dict,
        "Invalid session metadata",
    )

    rebuilt = session.session_metadata(
        descriptor,
        trust_hash,
        metadata["instance"],
        datetime.fromisoformat(
            metadata["calibration_timestamp_utc"]
        ),
        datetime.fromisoformat(
            metadata["retrieved_timestamp_utc"]
        ),
    )

    require(
        storage.canonical_json(metadata)
        == storage.canonical_json(rebuilt),
        "Session metadata binding mismatch",
    )

    descriptor_hash = session.validate_descriptor(
        descriptor
    )

    return {
        "schema": "qnoid-hardware-session-record-v1",
        "experiment": "012",
        "backend": "ibm_fez",
        "session_metadata": rebuilt,
        "sampler_configuration":
            sampler_configuration(descriptor_hash),
        "hardware_authorized": False,
    }


def session_path(workspace):

    storage.checked_directory(workspace)

    path = workspace / "SESSION.json"

    require(
        not path.is_symlink()
        and not path.is_junction(),
        "Invalid session record path",
    )

    return path


def read_session_record(
    workspace,
    expected_hash,
    descriptor,
    trust_hash,
):

    require(
        storage.valid_hash(expected_hash),
        "Invalid trusted session fingerprint",
    )

    path = session_path(workspace)

    require(
        path.is_file()
        and path.stat().st_nlink == 1,
        "Invalid session record file",
    )

    with path.open("rb") as handle:

        before = os.fstat(handle.fileno())

        require(
            0 < before.st_size <= MAX_SESSION_BYTES
            and before.st_nlink == 1,
            "Invalid session record size",
        )

        payload = handle.read(
            MAX_SESSION_BYTES + 1
        )

        after = os.fstat(handle.fileno())

        require(
            len(payload) == before.st_size
            == after.st_size
            and after.st_nlink == 1,
            "Session record changed during read",
        )

    require(
        digest(payload) == expected_hash,
        "Session record fingerprint mismatch",
    )

    record = strict_json(payload)

    require(
        type(record) is dict
        and "session_metadata" in record,
        "Invalid session record structure",
    )

    rebuilt = build_session_record(
        descriptor,
        trust_hash,
        record["session_metadata"],
    )

    require(
        storage.canonical_json(rebuilt) == payload,
        "Session record binding mismatch",
    )

    return record


def persist_session_record(
    workspace,
    descriptor,
    trust_hash,
    metadata,
):

    path = session_path(workspace)

    require(
        not os.path.lexists(path),
        "Existing session record; overwrite blocked",
    )

    record = build_session_record(
        descriptor,
        trust_hash,
        metadata,
    )

    payload = storage.canonical_json(record)

    require(
        0 < len(payload) <= MAX_SESSION_BYTES,
        "Session record size boundary exceeded",
    )

    fingerprint = digest(payload)

    with path.open("xb") as handle:

        require(
            handle.write(payload) == len(payload),
            "Incomplete session record write",
        )

        handle.flush()
        os.fsync(handle.fileno())

    restored = read_session_record(
        workspace,
        fingerprint,
        descriptor,
        trust_hash,
    )

    require(
        storage.canonical_json(restored) == payload,
        "Session record readback mismatch",
    )

    return {
        "filename": "SESSION.json",
        "bytes": len(payload),
        "sha256": fingerprint,
    }
