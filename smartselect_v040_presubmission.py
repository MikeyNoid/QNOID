"""SmartSelect v0.4.0 pre-submission safeguards.

Calibration and artifact integrity verification.
No hardware submission or credential collection.
"""

import hashlib
import io

from qiskit import qpy
from qiskit_ibm_runtime.ibm_backend import IBMBackend

import smartselect_v040_core as core
import smartselect_v040_storage as storage
import smartselect_v040_plan as planner
import smartselect_v040_scientific_planning as science
import smartselect_v040_hardware_evidence as evidence_storage
import smartselect_v040_submission_state as state

from smartselect_v040_bundle import strict_json
from smartselect_v040_core import require

canonical = storage.canonical_json


def digest(payload):
    return hashlib.sha256(payload).hexdigest()


def verify_calibration_snapshot(
    planned_snapshot,
    expected_hash,
    current_snapshot,
):

    require(
        storage.valid_hash(expected_hash),
        "Invalid expected calibration fingerprint",
    )

    require(
        digest(canonical(planned_snapshot))
        == expected_hash,
        "Planned calibration fingerprint mismatch",
    )

    require(
        digest(canonical(current_snapshot))
        == expected_hash,
        "Calibration changed since planning",
    )

    return True


def refresh_calibration(backend):

    require(
        type(backend) is IBMBackend,
        "Unexpected hardware backend type",
    )

    require(
        backend.name == "ibm_fez",
        "Unexpected hardware backend name",
    )

    require(
        getattr(backend, "_is_mock", None) is False,
        "Mock or unidentified backend rejected",
    )

    require(
        backend.configuration().simulator is False,
        "Simulator backend rejected",
    )

    properties = backend.properties(refresh=True)

    require(
        properties is not None,
        "Fresh calibration unavailable",
    )

    backend._convert_to_target(refresh=True)

    calibration = science.extract_calibrations(
        backend.target
    )

    require(
        digest(canonical(calibration["snapshot"]))
        == calibration["sha256"],
        "Refreshed calibration fingerprint mismatch",
    )

    return calibration


def restore_verified_circuits(
    plan,
    artifacts,
    expected_plan_hash,
):

    require(
        storage.valid_hash(expected_plan_hash),
        "Invalid trusted plan fingerprint",
    )

    require(
        digest(canonical(plan))
        == expected_plan_hash,
        "Trusted plan fingerprint mismatch",
    )

    require(
        type(artifacts) is dict,
        "Invalid artifact inventory",
    )

    names = {
        f"circuit_{index:03d}.qpy"
        for index in range(45)
    }

    inventory = plan["binary_inventory"]
    semantics = plan["semantic_inventory"]
    records = plan["submission_records"]

    require(
        set(artifacts) == set(inventory) == names,
        "Artifact inventory mismatch",
    )

    require(
        len(semantics) == len(records) == 45,
        "Submission inventory mismatch",
    )

    for field, value in (
        ("binary_inventory_sha256", inventory),
        ("semantic_inventory_sha256", semantics),
        ("submission_sha256", records),
        ("calibration_sha256", plan["calibration_snapshot"]),
    ):

        require(
            digest(canonical(value)) == plan[field],
            f"Evidence fingerprint mismatch: {field}",
        )

    total = 0

    for filename in sorted(names):

        payload = artifacts[filename]
        reference = inventory[filename]

        require(
            type(payload) is bytes
            and 0 < len(payload) <= 16 * 1024 * 1024,
            "Invalid circuit artifact",
        )

        require(
            type(reference["bytes"]) is int
            and reference["bytes"] == len(payload)
            and reference["binary_sha256"] == digest(payload),
            f"Circuit binary mismatch: {filename}",
        )

        total += len(payload)

    require(
        total == plan["total_artifact_bytes"]
        and total <= 64 * 1024 * 1024,
        "Artifact size boundary mismatch",
    )

    circuits = []

    for index in range(45):

        filename = f"circuit_{index:03d}.qpy"
        record = records[index]
        semantic = semantics[index]

        require(
            type(record["submission_index"]) is int
            and record["submission_index"] == index
            and semantic["index"] == index
            and semantic["group"] == record["group"]
            and semantic["setting"] == record["setting"]
            and semantic["submission_record_sha256"]
            == digest(canonical(record)),
            "Submission record binding mismatch",
        )

        require(
            record["calibration_sha256"]
            == plan["calibration_sha256"],
            "Submission calibration mismatch",
        )

        restored = qpy.load(
            io.BytesIO(artifacts[filename])
        )

        require(
            len(restored) == 1,
            "Restored circuit inventory mismatch",
        )

        circuit = restored[0]

        require(
            planner.semantic_fingerprint(circuit)
            == semantic["semantic_sha256"],
            f"Circuit semantic mismatch: {filename}",
        )

        require(
            list(core.initial_mapping(circuit))
            == record["selected"]
            and list(core.final_mapping(circuit))
            == record["selected"],
            f"Circuit layout mismatch: {filename}",
        )

        circuits.append(circuit)

    require(
        len(circuits) == 45,
        "Final circuit inventory mismatch",
    )

    return circuits


def verify_software_inventory(
    root,
    software,
    expected_software,
):

    storage.checked_directory(root)

    require(
        type(software) is dict
        and type(expected_software) is dict
        and software == expected_software
        and bool(software),
        "Unexpected software inventory",
    )

    for name, expected_hash in software.items():

        require(
            type(name) is str
            and storage.valid_hash(expected_hash),
            "Invalid software reference",
        )

        from pathlib import PurePosixPath

        relative = PurePosixPath(name)

        require(
            not relative.is_absolute()
            and ".." not in relative.parts
            and ":" not in name
            and chr(92) not in name
            and relative.as_posix() == name,
            "Invalid software path",
        )

        path = root.joinpath(*relative.parts)

        storage.checked_directory(path.parent)

        require(
            path.is_file()
            and not path.is_symlink()
            and not path.is_junction()
            and path.stat().st_nlink == 1,
            "Invalid software file",
        )

        require(
            digest(path.read_bytes()) == expected_hash,
            f"Software fingerprint mismatch: {name}",
        )

    return len(software)


def load_verified_preview(
    directory,
    trust_path,
    expected_trust_hash,
    root,
    expected_software,
):

    verification = evidence_storage.verify_with_trust(
        directory,
        trust_path,
        expected_trust_hash,
    )

    reference = evidence_storage.read_trust_reference(
        trust_path,
        expected_trust_hash,
    )

    require(
        verification["descriptor_sha256"]
        == reference["descriptor_sha256"],
        "Trusted descriptor changed",
    )

    payloads = {}

    for name, binding in reference["files"].items():

        payloads[name] = evidence_storage.read_file(
            directory,
            name,
            binding["bytes"],
            binding["sha256"],
        )

    plan = strict_json(payloads["plan.json"])
    descriptor = strict_json(payloads["descriptor.json"])
    software = strict_json(payloads["software.json"])

    state.validate_preview_boundary(plan)

    require(
        digest(payloads["software.json"])
        == descriptor["software_inventory_sha256"],
        "Software inventory binding mismatch",
    )

    verified_software = verify_software_inventory(
        root,
        software,
        expected_software,
    )

    artifacts = {
        name: payloads[name]
        for name in evidence_storage.ARTIFACT_FILES
    }

    circuits = restore_verified_circuits(
        plan,
        artifacts,
        descriptor["plan_sha256"],
    )

    return {
        "plan": plan,
        "descriptor": descriptor,
        "descriptor_sha256": reference["descriptor_sha256"],
        "trust_sha256": expected_trust_hash,
        "circuits": circuits,
        "verified_software_files": verified_software,
        "hardware_authorized": False,
    }
