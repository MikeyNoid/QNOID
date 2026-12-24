"""SmartSelect v0.4.0 hardware descriptor validation.

Validates evidence-bound confirmation.
Does not authenticate hardware provenance or grant execution.
"""

import hashlib
import hmac

from smartselect_v040_core import require
from smartselect_v040_storage import canonical_json as canonical
from smartselect_v040_evidence_authorization import valid_hash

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
    "schema": "qnoid-hardware-preview-descriptor-v1",
    "project": "QNOID",
    "component": "SmartSelect",
    "software_version": "0.4.0",
    "experiment": "012",
    "backend": "ibm_fez",
    "execution_mode": "hardware_preview",
    "hardware_authorized": False,
    "shots_per_circuit": 1000,
    "circuit_count": 45,
    "total_shots": 45000,
    "selection_seed": 5012,
    "submission_seed": 15012,
    "transpiler_seed": 7,
}

def digest(payload):
    return hashlib.sha256(payload).hexdigest()

def validate_descriptor(descriptor):

    require(
        type(descriptor) is dict,
        "Invalid hardware descriptor type",
    )

    require(
        set(descriptor)
        == set(FIXED_FIELDS) | set(HASH_FIELDS),
        "Unexpected hardware descriptor fields",
    )

    for name, expected in FIXED_FIELDS.items():

        actual = descriptor[name]

        require(
            type(actual) is type(expected)
            and actual == expected,
            f"Invalid hardware descriptor field: {name}",
        )

    for name in HASH_FIELDS:

        require(
            valid_hash(descriptor[name]),
            f"Invalid hardware fingerprint: {name}",
        )

    require(
        descriptor["shots_per_circuit"]
        * descriptor["circuit_count"]
        == descriptor["total_shots"],
        "Hardware shot total mismatch",
    )

    return digest(canonical(descriptor))

def confirmation_challenge(descriptor):

    return (
        "CONFIRM PREVIEW 012 ibm_fez 45000 "
        + validate_descriptor(descriptor)
    )

def verify_confirmation(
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
        "Trusted hardware descriptor mismatch",
    )

    require(
        type(confirmation) is str
        and confirmation.isascii(),
        "Invalid confirmation encoding or type",
    )

    require(
        hmac.compare_digest(
            confirmation,
            confirmation_challenge(descriptor),
        ),
        "Hardware preview confirmation mismatch",
    )

    return {
        "schema": "qnoid-hardware-confirmation-check-v1",
        "descriptor_sha256": actual_hash,
        "experiment": "012",
        "backend": "ibm_fez",
        "confirmation_verified": True,
        "hardware_authorized": False,
    }
