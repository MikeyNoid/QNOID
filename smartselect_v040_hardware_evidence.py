"""SmartSelect v0.4.0 hardware preview evidence storage.

Integrity verification only.
Does not authenticate processor provenance or authorize execution.
"""

import copy
import hashlib
import io
import os

from qiskit import qpy

import smartselect_v040_storage as storage
import smartselect_v040_bundle as bundle
import smartselect_v040_plan as planner
import smartselect_v040_hardware_descriptor as auth

from smartselect_v040_core import require
from smartselect_v040_evidence_authorization import valid_hash

from smartselect_v040_evidence_storage import (
    CONTROL_FILES,
    ARTIFACT_FILES,
    EXPECTED_FILES,
    checked_file,
    write_file,
    read_file,
    write_bundle,
)

canonical = storage.canonical_json
FIXED_FIELDS = auth.FIXED_FIELDS
validate_descriptor = auth.validate_descriptor

def digest(payload):
    return hashlib.sha256(payload).hexdigest()

def construct_bound_evidence(evidence, software):

    require(
        type(evidence) is dict
        and evidence.get("schema")
        == "qnoid-hardware-preview-evidence-v1"
        and evidence.get("execution_mode") == "hardware_preview"
        and evidence.get("backend") == "ibm_fez"
        and evidence.get("experiment") == "012"
        and evidence.get("hardware_authorized") is False,
        "Unexpected planning execution mode",
    )

    require(
        evidence["circuit_count"] == 45
        and evidence["shots_per_circuit"] == 1000
        and evidence["total_planned_shots"] == 45000,
        "Planning configuration mismatch",
    )

    references = {
        "calibration_sha256":
            evidence["calibration_snapshot"],
        "submission_sha256":
            evidence["submission_records"],
        "semantic_inventory_sha256":
            evidence["semantic_inventory"],
        "binary_inventory_sha256":
            evidence["binary_inventory"],
    }

    for name, content in references.items():

        require(
            digest(canonical(content)) == evidence[name],
            f"Evidence fingerprint mismatch: {name}",
        )

    artifacts = evidence["artifacts"]
    inventory = evidence["binary_inventory"]

    expected_names = {
        f"circuit_{i:03d}.qpy"
        for i in range(45)
    }

    require(
        set(artifacts) == set(inventory) == expected_names,
        "Artifact inventory mismatch",
    )

    require(
        len(evidence["submission_records"])
        == len(evidence["semantic_inventory"])
        == 45,
        "Submission inventory mismatch",
    )

    for index, record in enumerate(
        evidence["submission_records"]
    ):

        semantic = evidence["semantic_inventory"][index]

        require(
            record["submission_index"] == index
            and semantic["index"] == index
            and semantic["group"] == record["group"]
            and semantic["setting"] == record["setting"]
            and semantic["submission_record_sha256"]
            == digest(canonical(record)),
            "Submission semantic binding mismatch",
        )

        require(
            record["calibration_sha256"]
            == evidence["calibration_sha256"],
            "Submission calibration binding mismatch",
        )

        require(
            valid_hash(semantic["semantic_sha256"]),
            "Invalid semantic fingerprint",
        )

    total_bytes = 0

    for filename, payload in artifacts.items():

        reference = inventory[filename]

        require(
            type(payload) is bytes
            and 0 < len(payload) <= 16 * 1024 * 1024,
            "Invalid binary artifact",
        )

        require(
            reference["bytes"] == len(payload)
            and reference["binary_sha256"] == digest(payload),
            f"Binary artifact mismatch: {filename}",
        )

        total_bytes += len(payload)

    require(
        total_bytes == evidence["total_artifact_bytes"]
        and total_bytes <= 64 * 1024 * 1024,
        "Total artifact size mismatch",
    )

    plan = copy.deepcopy({
        key: value
        for key, value in evidence.items()
        if key != "artifacts"
    })

    plan_bytes = canonical(plan)
    plan_hash = digest(plan_bytes)

    software_hash = digest(canonical(software))

    manifest = {
        "schema": "qnoid-hardware-evidence-manifest-v1",
        "experiment": "012",
        "execution_mode": "hardware_preview",
        "hardware_authorized": False,
        "plan_sha256": plan_hash,
        "plan_bytes": len(plan_bytes),
        "calibration_sha256":
            evidence["calibration_sha256"],
        "submission_sha256":
            evidence["submission_sha256"],
        "semantic_inventory_sha256":
            evidence["semantic_inventory_sha256"],
        "binary_inventory_sha256":
            evidence["binary_inventory_sha256"],
        "software_inventory_sha256": software_hash,
        "circuit_count": 45,
        "total_artifact_bytes": total_bytes,
    }

    descriptor = {
        **FIXED_FIELDS,
        "plan_sha256": plan_hash,
        "manifest_sha256": digest(canonical(manifest)),
        "calibration_sha256":
            evidence["calibration_sha256"],
        "submission_sha256":
            evidence["submission_sha256"],
        "semantic_inventory_sha256":
            evidence["semantic_inventory_sha256"],
        "binary_inventory_sha256":
            evidence["binary_inventory_sha256"],
        "software_inventory_sha256": software_hash,
    }

    validate_descriptor(descriptor)

    return plan, manifest, descriptor

def prepare_bundle(evidence, software):

    plan, manifest, descriptor = (
        construct_bound_evidence(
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
        "schema": "qnoid-hardware-evidence-completion-v1",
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
        "schema": "qnoid-hardware-evidence-completion-v1",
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
        construct_bound_evidence(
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


def make_trust_reference(trusted, descriptor_hash):

    require(
        valid_hash(descriptor_hash),
        "Invalid trusted descriptor fingerprint",
    )

    require(
        type(trusted) is dict
        and set(trusted) == EXPECTED_FILES,
        "Invalid trusted inventory",
    )

    for name, reference in trusted.items():

        require(
            type(reference) is dict
            and set(reference) == {"bytes", "sha256"},
            "Invalid trusted file reference",
        )

        require(
            type(reference["bytes"]) is int
            and 0 < reference["bytes"] <= 16 * 1024 * 1024
            and valid_hash(reference["sha256"]),
            "Invalid trusted file binding",
        )

    require(
        trusted["descriptor.json"]["sha256"]
        == descriptor_hash,
        "Descriptor trust binding mismatch",
    )

    return {
        "schema": "qnoid-hardware-trust-reference-v1",
        "experiment": "012",
        "backend": "ibm_fez",
        "hardware_authorized": False,
        "descriptor_sha256": descriptor_hash,
        "files": copy.deepcopy(trusted),
    }


def write_trust_reference(path, reference):

    storage.checked_directory(path.parent)

    require(
        path.name == "TRUST.json"
        and not os.path.lexists(path),
        "Invalid or existing trust destination",
    )

    rebuilt = make_trust_reference(
        reference["files"],
        reference["descriptor_sha256"],
    )

    require(
        canonical(reference) == canonical(rebuilt),
        "Invalid trust reference",
    )

    payload = canonical(reference)

    with path.open("xb") as handle:

        require(
            handle.write(payload) == len(payload),
            "Incomplete trust reference write",
        )

        handle.flush()
        os.fsync(handle.fileno())

    require(
        path.read_bytes() == payload,
        "Trust reference readback mismatch",
    )

    return digest(payload)


def read_trust_reference(path, expected_hash):

    require(
        valid_hash(expected_hash),
        "Invalid external trust fingerprint",
    )

    storage.checked_directory(path.parent)

    require(
        path.name == "TRUST.json"
        and not path.is_symlink()
        and not path.is_junction()
        and path.is_file()
        and path.stat().st_nlink == 1,
        "Invalid trust reference path",
    )

    with path.open("rb") as handle:

        before = os.fstat(handle.fileno())

        require(
            0 < before.st_size <= 65536
            and before.st_nlink == 1,
            "Invalid trust reference size",
        )

        payload = handle.read(65537)

        after = os.fstat(handle.fileno())

        require(
            before.st_size == after.st_size == len(payload)
            and after.st_nlink == 1,
            "Trust reference changed during read",
        )

    require(
        digest(payload) == expected_hash,
        "External trust fingerprint mismatch",
    )

    reference = bundle.strict_json(payload)

    rebuilt = make_trust_reference(
        reference["files"],
        reference["descriptor_sha256"],
    )

    require(
        canonical(reference) == canonical(rebuilt),
        "Invalid trust reference content",
    )

    return reference


def verify_with_trust(directory, trust_path, expected_hash):

    require(
        trust_path.parent.resolve() != directory.resolve(),
        "Trust reference must be outside evidence bundle",
    )

    reference = read_trust_reference(
        trust_path, expected_hash
    )

    return verify_bundle(
        directory,
        reference["files"],
        reference["descriptor_sha256"],
    )
