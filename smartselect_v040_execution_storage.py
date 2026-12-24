import hashlib

import os

import re

from pathlib import Path

import smartselect_v040_storage as storage

import smartselect_v040_bundle as bundle

def require(condition, message):
    if not condition:
        raise RuntimeError(message)

def digest(payload):
    return hashlib.sha256(payload).hexdigest()

EXECUTION_FILES = frozenset({
    "SUBMISSION_INTENT.json",
    "JOB.json",
    "RESULTS.json",
})

MAX_RECORD_BYTES = 16 * 1024 * 1024

def execution_filename(name):

    return (
        type(name) is str
        and name in EXECUTION_FILES
    )

def execution_path(directory, filename):

    require(
        execution_filename(filename),
        "Invalid execution filename"
    )

    directory = storage.checked_directory(directory)

    path = directory / filename

    require(
        not path.is_symlink()
        and not path.is_junction(),
        "Linked execution path unsupported"
    )

    return path

def execution_write(directory, filename, payload):

    require(
        type(payload) is bytes,
        "Invalid execution payload type"
    )

    require(
        0 < len(payload) <= MAX_RECORD_BYTES,
        "Invalid execution payload size"
    )

    value = bundle.strict_json(payload)

    require(
        type(value) is dict,
        "Execution record must be an object"
    )

    path = execution_path(directory, filename)

    try:

        with path.open("xb") as stream:

            written = stream.write(payload)

            require(
                written == len(payload),
                "Incomplete execution record write"
            )

            stream.flush()
            os.fsync(stream.fileno())

    except FileExistsError as exc:

        raise RuntimeError(
            "Execution record already exists"
        ) from exc

    execution_read_verified(
        directory,
        filename,
        len(payload),
        digest(payload),
    )

    return {
        "filename": filename,
        "bytes": len(payload),
        "sha256": digest(payload),
    }

def execution_read(directory, filename):

    path = execution_path(directory, filename)

    require(
        path.is_file()
        and path.stat().st_nlink == 1,
        "Missing or hardlinked execution record"
    )

    with path.open("rb") as stream:

        before = os.fstat(stream.fileno())

        require(
            before.st_nlink == 1,
            "Hardlinked execution record"
        )

        require(
            0 < before.st_size <= MAX_RECORD_BYTES,
            "Invalid execution record size"
        )

        payload = stream.read(before.st_size + 1)

        after = os.fstat(stream.fileno())

        require(
            len(payload) == before.st_size
            and after.st_size == before.st_size
            and after.st_nlink == 1,
            "Execution record changed during read"
        )

    require(
        path.is_file()
        and path.stat().st_nlink == 1
        and not path.is_symlink()
        and not path.is_junction(),
        "Execution record path changed"
    )

    return payload

def execution_read_verified(
    directory,
    filename,
    expected_size,
    expected_hash,
):

    require(
        type(expected_size) is int
        and 0 < expected_size <= MAX_RECORD_BYTES,
        "Invalid expected record size"
    )

    require(
        storage.valid_hash(expected_hash),
        "Invalid expected record fingerprint"
    )

    payload = execution_read(
        directory,
        filename,
    )

    require(
        len(payload) == expected_size,
        "Execution record size mismatch"
    )

    require(
        digest(payload) == expected_hash,
        "Execution record fingerprint mismatch"
    )

    value = bundle.strict_json(payload)

    require(
        type(value) is dict,
        "Execution record must be an object"
    )

    return payload

def execution_read_record(directory, filename):

    value = bundle.strict_json(
        execution_read(directory, filename)
    )

    require(
        type(value) is dict,
        "Execution record must be an object"
    )

    return value
