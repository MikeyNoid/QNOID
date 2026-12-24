"""SmartSelect v0.4.0 offline evidence authorization.

Binds synthetic planning evidence to an offline descriptor.
Does not authorize or submit hardware jobs.
"""

import copy
import hashlib
import hmac

from smartselect_v040_core import require
from smartselect_v040_storage import canonical_json as canonical

def digest(payload):
    return hashlib.sha256(payload).hexdigest()

HASH_FIELDS = (
    "plan_sha256",
    "manifest_sha256",
    "calibration_sha256",
    "submission_sha256",
    "semantic_inventory_sha256",
    "binary_inventory_sha256",
    "software_inventory_sha256",
)

FIXED_FIELDS = {
    "schema": "qnoid-hardware-authorization-prototype-v1",
    "project": "QNOID",
    "component": "SmartSelect",
    "software_version": "0.4.0",
    "experiment": "012",
    "backend": "ibm_fez",
    "execution_mode": "offline_authorization_test",
    "hardware_authorized": False,
    "shots_per_circuit": 1000,
    "circuit_count": 45,
    "total_shots": 45000,
    "selection_seed": 5012,
    "submission_seed": 15012,
    "transpiler_seed": 7,
}

def valid_hash(value):

    return (
        type(value) is str
        and len(value) == 64
        and all(c in "0123456789abcdef" for c in value)
    )

def validate_descriptor(descriptor):

    require(
        type(descriptor) is dict,
        "Invalid authorization descriptor",
    )

    require(
        set(descriptor) ==
        set(FIXED_FIELDS) | set(HASH_FIELDS),
        "Unexpected authorization fields",
    )

    for name, expected in FIXED_FIELDS.items():

        actual = descriptor[name]

        require(
            type(actual) is type(expected)
            and actual == expected,
            f"Invalid authorization field: {name}",
        )

    for name in HASH_FIELDS:

        require(
            valid_hash(descriptor[name]),
            f"Invalid authorization fingerprint: {name}",
        )

    require(
        descriptor["shots_per_circuit"]
        * descriptor["circuit_count"]
        == descriptor["total_shots"],
        "Authorization shot total mismatch",
    )

    return digest(canonical(descriptor))

def authorization_challenge(descriptor):

    fingerprint = validate_descriptor(descriptor)

    return "TEST AUTHORIZE 012 " + fingerprint

def verify_authorization(
    descriptor,
    expected_descriptor_hash,
    confirmation,
):

    require(
        valid_hash(expected_descriptor_hash),
        "Invalid trusted descriptor fingerprint",
    )

    actual_hash = validate_descriptor(descriptor)

    require(
        hmac.compare_digest(
            actual_hash,
            expected_descriptor_hash,
        ),
        "Trusted descriptor fingerprint mismatch",
    )

    require(
        type(confirmation) is str,
        "Invalid confirmation type",
    )

    require(
        confirmation.isascii(),
        "Invalid confirmation encoding",
    )

    require(
        hmac.compare_digest(
            confirmation,
            authorization_challenge(descriptor),
        ),
        "Authorization confirmation mismatch",
    )

    return {
        "schema": "qnoid-offline-authorization-result-v1",
        "descriptor_sha256": actual_hash,
        "experiment": descriptor["experiment"],
        "backend": descriptor["backend"],
        "confirmation_verified": True,
        "hardware_authorized": False,
    }

def construct_bound_evidence(evidence, software):

    require(
        evidence["execution_mode"] == "synthetic_prototype"
        and evidence["hardware_authorized"] is False,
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
        "schema": "qnoid-offline-evidence-manifest-v1",
        "experiment": "012",
        "execution_mode": "synthetic_prototype",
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
