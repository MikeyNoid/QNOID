"""SmartSelect v0.4.0 synthetic evidence bundle integration."""

import copy
import json
import os
from pathlib import Path

import smartselect_v040_plan as planner
import smartselect_v040_storage as storage

require = storage.require
digest = storage.digest
canonical_json = storage.canonical_json

ARTIFACT_NAMES = frozenset(
    f"circuit_{index:03d}.qpy"
    for index in range(45)
)

ROOT_NAMES = frozenset(
    storage.CONTROL_FILES | {"artifacts"}
)


def strict_json(payload):

    require(
        type(payload) is bytes
        and storage.valid_size(len(payload)),
        "Invalid JSON payload"
    )

    def unique_pairs(pairs):

        result = {}

        for key, value in pairs:

            require(
                key not in result,
                "Duplicate JSON key"
            )

            result[key] = value

        return result

    def reject_constant(value):
        raise RuntimeError(
            f"Invalid JSON constant: {value}"
        )

    value = json.loads(
        payload.decode("utf-8", errors="strict"),
        object_pairs_hook=unique_pairs,
        parse_constant=reject_constant,
    )

    require(
        canonical_json(value) == payload,
        "Noncanonical JSON payload"
    )

    return value


def sidecar_bytes(fingerprint, filename):

    require(
        storage.valid_hash(fingerprint),
        "Invalid sidecar fingerprint"
    )

    require(
        filename in {
            "plan.json",
            "trusted_manifest.json",
        },
        "Invalid sidecar target"
    )

    return (
        f"{fingerprint}  {filename}\n"
    ).encode("ascii")


def completion_bytes(manifest_hash):

    require(
        storage.valid_hash(manifest_hash),
        "Invalid completion fingerprint"
    )

    return canonical_json({
        "schema": "qnoid-storage-completion-v1",
        "execution_mode": "synthetic_prototype",
        "manifest_sha256": manifest_hash,
    })


def verify_inventory(directory, expected_names):

    directory = storage.checked_directory(directory)

    require(
        {path.name for path in directory.iterdir()}
        == set(expected_names),
        "Directory inventory mismatch"
    )


def read_bound_file(
    directory,
    filename,
    expected_size,
    expected_hash,
):

    path = storage.checked_path(
        directory, filename
    )

    require(
        path.is_file()
        and path.stat().st_nlink == 1,
        "Invalid or hardlinked storage file"
    )

    payload = storage.read_verified(
        directory,
        filename,
        expected_size,
        expected_hash,
    )

    require(
        path.is_file()
        and path.stat().st_nlink == 1
        and not path.is_symlink()
        and not path.is_junction(),
        "Storage file changed during read"
    )

    return payload


def read_exact(directory, filename, expected):

    return read_bound_file(
        directory,
        filename,
        len(expected),
        digest(expected),
    )


def validate_trusted_references(
    trusted_records,
    trusted_semantics,
    trusted_calibration_hash,
    trusted_submission_hash,
    trusted_binary_inventory,
):

    require(
        type(trusted_records) in (list, tuple)
        and len(trusted_records) == 45,
        "Invalid trusted record inventory"
    )

    require(
        type(trusted_semantics) in (list, tuple)
        and len(trusted_semantics) == 45
        and all(
            storage.valid_hash(value)
            for value in trusted_semantics
        ),
        "Invalid trusted semantic inventory"
    )

    require(
        storage.valid_hash(trusted_calibration_hash)
        and storage.valid_hash(trusted_submission_hash),
        "Invalid trusted evidence fingerprints"
    )

    require(
        digest(canonical_json(trusted_records))
        == trusted_submission_hash,
        "Trusted submission fingerprint mismatch"
    )

    require(
        type(trusted_binary_inventory) is dict
        and set(trusted_binary_inventory)
        == ARTIFACT_NAMES,
        "Invalid trusted binary inventory"
    )

    for index, record in enumerate(trusted_records):

        require(
            type(record) is dict
            and "artifact" not in record
            and type(record.get("submission_index")) is int
            and record["submission_index"] == index
            and record.get("calibration_sha256")
            == trusted_calibration_hash,
            "Invalid trusted submission record"
        )

        reference = trusted_binary_inventory[
            f"circuit_{index:03d}.qpy"
        ]

        require(
            type(reference) is dict
            and set(reference)
            == {"bytes", "binary_sha256"}
            and storage.valid_size(reference["bytes"])
            and storage.valid_hash(
                reference["binary_sha256"]
            ),
            "Invalid trusted binary reference"
        )


def prepare_manifest(
    plan,
    artifacts,
    expected_plan_hash,
    trusted_records,
    trusted_semantics,
    trusted_calibration_hash,
    trusted_submission_hash,
    trusted_binary_inventory,
):

    validate_trusted_references(
        trusted_records,
        trusted_semantics,
        trusted_calibration_hash,
        trusted_submission_hash,
        trusted_binary_inventory,
    )

    planner.validate_metadata(plan)

    planner.validate_artifact_boundary(
        plan,
        artifacts,
        expected_plan_hash,
        trusted_records,
        trusted_semantics,
        trusted_calibration_hash,
        trusted_submission_hash,
        trusted_binary_inventory,
    )

    plan_bytes = canonical_json(plan)

    records = []

    for index, record in enumerate(
        plan["submission_order"]
    ):

        artifact = record["artifact"]

        records.append({
            "submission_index": index,
            "filename": artifact["filename"],
            "bytes": artifact["bytes"],
            "binary_sha256": artifact["binary_sha256"],
            "semantic_sha256": artifact["semantic_sha256"],
            "submission_record_sha256": digest(
                canonical_json(trusted_records[index])
            ),
        })

    manifest = storage.build_manifest(
        plan_bytes,
        records,
        trusted_calibration_hash,
        trusted_submission_hash,
    )

    manifest_bytes = canonical_json(manifest)

    require(
        storage.valid_size(len(manifest_bytes)),
        "Invalid manifest payload size"
    )

    return manifest


def verify_bundle(
    directory,
    expected_manifest_size,
    expected_manifest_hash,
    expected_plan_hash,
    trusted_records,
    trusted_semantics,
    trusted_calibration_hash,
    trusted_submission_hash,
    trusted_binary_inventory,
):

    validate_trusted_references(
        trusted_records,
        trusted_semantics,
        trusted_calibration_hash,
        trusted_submission_hash,
        trusted_binary_inventory,
    )

    directory = storage.checked_directory(directory)

    verify_inventory(directory, ROOT_NAMES)

    artifact_directory = storage.checked_directory(
        directory / "artifacts"
    )

    verify_inventory(
        artifact_directory,
        ARTIFACT_NAMES,
    )

    read_exact(
        directory,
        "COMPLETE.json",
        completion_bytes(expected_manifest_hash),
    )

    manifest_bytes = read_bound_file(
        directory,
        "trusted_manifest.json",
        expected_manifest_size,
        expected_manifest_hash,
    )

    manifest = strict_json(manifest_bytes)

    storage.validate_manifest(
        manifest,
        expected_manifest_hash,
    )

    read_exact(
        directory,
        "trusted_manifest.sha256",
        sidecar_bytes(
            expected_manifest_hash,
            "trusted_manifest.json",
        ),
    )

    require(
        manifest["plan"]["sha256"]
        == expected_plan_hash,
        "Independent plan fingerprint mismatch"
    )

    plan_bytes = read_bound_file(
        directory,
        "plan.json",
        manifest["plan"]["bytes"],
        expected_plan_hash,
    )

    plan = strict_json(plan_bytes)

    read_exact(
        directory,
        "plan.sha256",
        sidecar_bytes(
            expected_plan_hash,
            "plan.json",
        ),
    )

    require(
        manifest["calibration_sha256"]
        == trusted_calibration_hash
        and manifest["submission_evidence_sha256"]
        == trusted_submission_hash,
        "Independent manifest evidence mismatch"
    )

    artifacts = {}

    for index, record in enumerate(
        manifest["artifacts"]
    ):

        filename = record["filename"]

        trusted = trusted_binary_inventory[filename]

        require(
            record["bytes"] == trusted["bytes"]
            and record["binary_sha256"]
            == trusted["binary_sha256"]
            and record["semantic_sha256"]
            == trusted_semantics[index]
            and record["submission_record_sha256"]
            == digest(
                canonical_json(trusted_records[index])
            ),
            "Independent artifact reference mismatch"
        )

        artifacts[filename] = read_bound_file(
            artifact_directory,
            filename,
            trusted["bytes"],
            trusted["binary_sha256"],
        )

    rebuilt_manifest = prepare_manifest(
        plan,
        artifacts,
        expected_plan_hash,
        trusted_records,
        trusted_semantics,
        trusted_calibration_hash,
        trusted_submission_hash,
        trusted_binary_inventory,
    )

    require(
        canonical_json(rebuilt_manifest)
        == manifest_bytes,
        "Manifest and plan binding mismatch"
    )

    verify_inventory(directory, ROOT_NAMES)

    verify_inventory(
        artifact_directory,
        ARTIFACT_NAMES,
    )

    # No QPY deserialization occurs before this point.

    restored = planner.validate_bound(
        plan,
        artifacts,
        expected_plan_hash,
        trusted_records,
        trusted_semantics,
        trusted_calibration_hash,
        trusted_submission_hash,
        trusted_binary_inventory,
    )

    require(
        len(restored) == 45,
        "Restored circuit inventory mismatch"
    )

    return {
        "plan": plan,
        "manifest": manifest,
        "artifacts": artifacts,
        "circuits": restored,
    }


def write_bundle(
    directory,
    plan,
    artifacts,
    expected_plan_hash,
    trusted_records,
    trusted_semantics,
    trusted_calibration_hash,
    trusted_submission_hash,
    trusted_binary_inventory,
):

    directory = Path(directory)

    require(
        directory.is_absolute(),
        "Bundle destination must be absolute"
    )

    storage.checked_directory(directory.parent)

    require(
        not os.path.lexists(directory),
        "Bundle destination already exists"
    )

    plan = copy.deepcopy(plan)
    artifacts = dict(artifacts)

    trusted_records = copy.deepcopy(trusted_records)
    trusted_semantics = tuple(trusted_semantics)
    trusted_binary_inventory = copy.deepcopy(
        trusted_binary_inventory
    )

    manifest = prepare_manifest(
        plan,
        artifacts,
        expected_plan_hash,
        trusted_records,
        trusted_semantics,
        trusted_calibration_hash,
        trusted_submission_hash,
        trusted_binary_inventory,
    )

    plan_bytes = canonical_json(plan)
    manifest_bytes = canonical_json(manifest)
    manifest_hash = digest(manifest_bytes)

    # Validate circuit semantics before creating files.

    restored = planner.validate_bound(
        plan,
        artifacts,
        expected_plan_hash,
        trusted_records,
        trusted_semantics,
        trusted_calibration_hash,
        trusted_submission_hash,
        trusted_binary_inventory,
    )

    require(
        len(restored) == 45,
        "Prewrite circuit inventory mismatch"
    )

    directory.mkdir(
        parents=False,
        exist_ok=False,
    )

    artifact_directory = directory / "artifacts"

    artifact_directory.mkdir(
        parents=False,
        exist_ok=False,
    )

    controls = {
        "plan.json": plan_bytes,
        "plan.sha256": sidecar_bytes(
            expected_plan_hash, "plan.json"
        ),
        "trusted_manifest.json": manifest_bytes,
        "trusted_manifest.sha256": sidecar_bytes(
            manifest_hash, "trusted_manifest.json"
        ),
    }

    for filename, payload in controls.items():

        storage.write_exclusive(
            directory, filename, payload
        )

        read_exact(
            directory, filename, payload
        )

    for filename in sorted(ARTIFACT_NAMES):

        payload = artifacts[filename]

        storage.write_exclusive(
            artifact_directory,
            filename,
            payload,
        )

        read_exact(
            artifact_directory,
            filename,
            payload,
        )

    verify_inventory(
        directory,
        ROOT_NAMES - {"COMPLETE.json"},
    )

    verify_inventory(
        artifact_directory,
        ARTIFACT_NAMES,
    )

    # Completion is deliberately written last.

    marker = completion_bytes(manifest_hash)

    storage.write_exclusive(
        directory,
        "COMPLETE.json",
        marker,
    )

    read_exact(
        directory,
        "COMPLETE.json",
        marker,
    )

    verify_inventory(directory, ROOT_NAMES)

    return {
        "manifest_sha256": manifest_hash,
        "manifest_bytes": len(manifest_bytes),
        "plan_sha256": expected_plan_hash,
        "artifact_count": 45,
        "hardware_authorized": False,
    }
