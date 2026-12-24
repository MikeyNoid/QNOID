"""SmartSelect v0.4.0 offline evidence storage.

Synthetic planning evidence only.
No hardware authorization or submission.
"""

import copy
import hashlib
import io
import os

from qiskit import qpy

import smartselect_v040_storage as storage
import smartselect_v040_bundle as bundle
import smartselect_v040_plan as planner
import smartselect_v040_evidence_authorization as auth

from smartselect_v040_core import require

canonical = storage.canonical_json

def digest(payload):
    return hashlib.sha256(payload).hexdigest()

CONTROL_FILES = frozenset({
    "plan.json",
    "manifest.json",
    "software.json",
    "descriptor.json",
    "COMPLETE.json",
})

ARTIFACT_FILES = frozenset(
    f"circuit_{i:03d}.qpy"
    for i in range(45)
)

EXPECTED_FILES = CONTROL_FILES | ARTIFACT_FILES

def checked_file(directory, filename):

    require(
        type(filename) is str
        and filename in EXPECTED_FILES,
        "Unexpected evidence filename",
    )

    storage.checked_directory(directory)

    path = directory / filename

    require(
        not path.is_symlink()
        and not path.is_junction(),
        "Linked evidence path rejected",
    )

    return path

def write_file(directory, filename, payload):

    require(
        type(payload) is bytes
        and 0 < len(payload) <= 16 * 1024 * 1024,
        "Invalid evidence payload",
    )

    path = checked_file(directory, filename)

    with path.open("xb") as handle:

        require(
            handle.write(payload) == len(payload),
            "Incomplete evidence write",
        )

        handle.flush()
        os.fsync(handle.fileno())

    require(
        path.read_bytes() == payload,
        "Evidence write readback mismatch",
    )

def read_file(directory, filename, expected_size, expected_hash):

    require(
        type(expected_size) is int
        and 0 < expected_size <= 16 * 1024 * 1024,
        "Invalid trusted evidence size",
    )

    require(
        auth.valid_hash(expected_hash),
        "Invalid trusted evidence fingerprint",
    )

    path = checked_file(directory, filename)

    require(
        path.is_file()
        and path.stat().st_nlink == 1,
        "Invalid evidence file",
    )

    with path.open("rb") as handle:

        before = os.fstat(handle.fileno())

        require(
            before.st_size == expected_size
            and before.st_nlink == 1,
            "Evidence file size or link mismatch",
        )

        payload = handle.read(expected_size + 1)

        after = os.fstat(handle.fileno())

        require(
            after.st_size == expected_size
            and after.st_nlink == 1,
            "Evidence file changed during read",
        )

    require(
        len(payload) == expected_size
        and digest(payload) == expected_hash,
        "Evidence fingerprint mismatch",
    )

    checked_file(directory, filename)

    return payload

def prepare_bundle(evidence, software):

    plan, manifest, descriptor = (
        auth.construct_bound_evidence(
            evidence, software
        )
    )

    payloads = {
        "plan.json": canonical(plan),
        "manifest.json": canonical(manifest),
        "software.json": canonical(software),
        "descriptor.json": canonical(descriptor),
    }

    payloads.update(evidence["artifacts"])

    completion = {
        "schema": "qnoid-offline-evidence-completion-v1",
        "experiment": "012",
        "hardware_authorized": False,
        "descriptor_sha256":
            auth.validate_descriptor(descriptor),
        "manifest_sha256":
            digest(payloads["manifest.json"]),
    }

    payloads["COMPLETE.json"] = canonical(completion)

    require(
        set(payloads) == EXPECTED_FILES,
        "Prepared evidence inventory mismatch",
    )

    trusted = {
        name: {
            "bytes": len(payload),
            "sha256": digest(payload),
        }
        for name, payload in payloads.items()
    }

    return payloads, trusted

def write_bundle(directory, payloads):

    require(
        set(payloads) == EXPECTED_FILES,
        "Unexpected bundle inventory",
    )

    storage.checked_directory(directory.parent)

    require(
        not os.path.lexists(directory),
        "Evidence destination already exists",
    )

    directory.mkdir(exist_ok=False)

    for filename in sorted(
        EXPECTED_FILES - {"COMPLETE.json"}
    ):

        write_file(
            directory,
            filename,
            payloads[filename],
        )

    require(
        {p.name for p in directory.iterdir()}
        == EXPECTED_FILES - {"COMPLETE.json"},
        "Incomplete precompletion inventory",
    )

    write_file(
        directory,
        "COMPLETE.json",
        payloads["COMPLETE.json"],
    )

def verify_bundle(directory, trusted, expected_descriptor_hash):

    storage.checked_directory(directory)

    require(
        set(trusted) == EXPECTED_FILES,
        "Trusted evidence inventory mismatch",
    )

    require(
        {p.name for p in directory.iterdir()}
        == EXPECTED_FILES,
        "Stored evidence inventory mismatch",
    )

    payloads = {}

    for filename in sorted(EXPECTED_FILES):

        reference = trusted[filename]

        payloads[filename] = read_file(
            directory,
            filename,
            reference["bytes"],
            reference["sha256"],
        )

    controls = {
        filename: bundle.strict_json(
            payloads[filename]
        )
        for filename in CONTROL_FILES
    }

    plan = controls["plan.json"]
    manifest = controls["manifest.json"]
    software = controls["software.json"]
    descriptor = controls["descriptor.json"]
    completion = controls["COMPLETE.json"]

    require(
        auth.validate_descriptor(descriptor)
        == expected_descriptor_hash,
        "Trusted descriptor mismatch",
    )

    expected_completion = {
        "schema": "qnoid-offline-evidence-completion-v1",
        "experiment": "012",
        "hardware_authorized": False,
        "descriptor_sha256":
            expected_descriptor_hash,
        "manifest_sha256":
            digest(payloads["manifest.json"]),
    }

    require(
        completion == expected_completion,
        "Completion marker mismatch",
    )

    evidence = copy.deepcopy(plan)

    evidence["artifacts"] = {
        filename: payloads[filename]
        for filename in ARTIFACT_FILES
    }

    rebuilt_plan, rebuilt_manifest, rebuilt_descriptor = (
        auth.construct_bound_evidence(
            evidence, software
        )
    )

    require(
        canonical(rebuilt_plan)
        == payloads["plan.json"],
        "Reconstructed plan mismatch",
    )

    require(
        canonical(rebuilt_manifest)
        == payloads["manifest.json"],
        "Reconstructed manifest mismatch",
    )

    require(
        canonical(rebuilt_descriptor)
        == payloads["descriptor.json"],
        "Reconstructed descriptor mismatch",
    )

    for index in range(45):

        filename = f"circuit_{index:03d}.qpy"

        restored = qpy.load(
            io.BytesIO(payloads[filename])
        )

        require(
            len(restored) == 1,
            "Restored circuit inventory mismatch",
        )

        require(
            planner.semantic_fingerprint(restored[0])
            == plan["semantic_inventory"][index][
                "semantic_sha256"
            ],
            f"Restored semantic mismatch: {filename}",
        )

    require(
        {p.name for p in directory.iterdir()}
        == EXPECTED_FILES,
        "Evidence inventory changed during verification",
    )

    return {
        "descriptor_sha256":
            expected_descriptor_hash,
        "verified_files": len(payloads),
        "verified_circuits": 45,
        "hardware_authorized": False,
    }
