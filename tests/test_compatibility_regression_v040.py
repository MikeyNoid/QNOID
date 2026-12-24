# QNOID SmartSelect v0.4.0 compatibility regression
# Synthetic integration controls only.
# Run from the QNOID project root.
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import smartselect_v040_compatibility as extracted_compatibility

import copy
import hashlib
from pathlib import Path

def require(condition, message):
    if not condition:
        raise RuntimeError(message)

def digest(payload):
    return hashlib.sha256(payload).hexdigest()

print("=== STEP 143A.3G.4B ===")

root = Path.cwd().resolve()

require(
    root == (Path.home() / "QNOID").resolve(),
    "Unexpected project directory",
)

pins = {
    "smartselect_v040_core.py":
        "cf1aadc5c15de369924a6521411b7b024a4c262d02f604ccdedcf9868097d62b",
    "smartselect_v040_plan.py":
        "d0afad8bd8432bd64fc5dd41f4f4b53d7cded91653997f381d7ea677cc66b7db",
    "smartselect_v040_storage.py":
        "bbe29b91a5710b709c1e8ab29380f6804a6fbac08519f18e37ea72156ddd6c9a",
    "smartselect_v040_bundle.py":
        "7f3752cf1bf9675f742d7a46a1d854a1177218e083bc07884d5c8da118c31873",
    "tests/test_bundle_regression_v040.py":
        "30b6ce1b5ab68ae4893f843d5faf1374e427e6396bfd371d14f4885c5379532e",
    "smartselect_v040_execution_storage.py":
        "d50b7dc6538722ad2f62a117a4f163cda2efb766d8541f18a50372a314aad00b",
    "tests/test_execution_storage_v040.py":
        "03d7f4efb261110c465727f937d6b6100d2ff34724b81f4780aec23568495ded",
    "smartselect_v040_execution.py":
        "b81417b8eff95f317ee7b707b9e9538c1eeb73f13f42c474775066888514eeaf",
    "tests/test_execution_regression_v040.py":
        "81baa3b2dcd4f9121395cd2aa11b71804321db5229bbee29224c9b154e08aa9d",
    "smartselect_v040_results.py":
        "132d67fdb7a5eaed937a5022a2967a27e96a05ce4b5df37c0b7fec1cf8e6f50a",
    "tests/test_results_regression_v040.py":
        "672a7c2f8e74983cf81751b780e6fb968be1209adb1ed012c8ce6d915e50aba5",
    "tests/test_compiled_submission_original.py":
        "bb5feb1338c129a3461c0c9eef42abf931067de09bdb54ed553e80bf1b0bbffb",
}

protected = {}

for name, expected in pins.items():

    require(
        len(expected) == 64
        and all(c in "0123456789abcdef" for c in expected),
        f"Invalid fingerprint: {name}",
    )

    path = root / name
    sidecar = path.with_suffix(".sha256")

    payload = path.read_bytes()
    sidecar_payload = sidecar.read_bytes()

    require(
        digest(payload) == expected,
        f"Source fingerprint mismatch: {name}",
    )

    require(
        sidecar_payload ==
        f"{expected}  {path.name}\n".encode("ascii"),
        f"Sidecar mismatch: {name}",
    )

    protected[path] = payload
    protected[sidecar] = sidecar_payload

require(
    len(protected) == 24,
    "Protected inventory mismatch",
)

print("Permanent dependencies: 24/24 MATCH")

import random

import smartselect_v040_plan as planner
import smartselect_v040_storage as storage
import smartselect_v040_results as results

from qiskit.primitives.containers import (
    BitArray,
    DataBin,
    PrimitiveResult,
    SamplerPubResult,
)

for module in (planner, storage, results):

    require(
        Path(module.__file__).resolve()
        == root / f"{module.__name__}.py",
        "Unexpected module import path",
    )

GROUP_MAP = extracted_compatibility.GROUP_MAP

SETTINGS = extracted_compatibility.SETTINGS

require(
    set(GROUP_MAP) ==
    set(planner.trusted_metadata["groups"]),
    "Planner group inventory mismatch",
)

require(
    set(GROUP_MAP.values()) == set(results.GROUPS),
    "Results group inventory mismatch",
)

require(
    len(set(GROUP_MAP.values())) == 9,
    "Group mapping collision",
)

require(
    tuple(results.SETTINGS) == SETTINGS,
    "Measurement setting mismatch",
)

canonical = storage.canonical_json

adapt_submission_records = extracted_compatibility.adapt_submission_records

print("\n=== GROUP COMPATIBILITY CONTROLS ===")

for original, mapped in GROUP_MAP.items():
    print(f"MAPPING: {original} -> {mapped}")

records = [
    {
        "group": group,
        "setting": setting,
        "calibration_sha256": "a" * 64,
        "synthetic_fixture": True,
    }
    for group in GROUP_MAP
    for setting in SETTINGS
]

random.Random(15012).shuffle(records)

for index, record in enumerate(records):
    record["submission_index"] = index

original_bytes = canonical(records)
trusted_hash = digest(original_bytes)

rejections = []
positive = []

def rejected(label, candidate, expected, message):

    try:
        adapt_submission_records(candidate, expected)

    except RuntimeError as exc:

        require(
            message in str(exc),
            f"Unexpected rejection: {label}: {exc}",
        )

        rejections.append(label)
        print(f"REJECTED: {label}: {exc}")

    else:
        raise RuntimeError(
            f"Invalid submission accepted: {label}"
        )

try:

    adapted = adapt_submission_records(
        records, trusted_hash
    )

    require(len(adapted) == 45,
            "Adapted inventory mismatch")

    require(
        canonical(records) == original_bytes,
        "Original submission evidence changed",
    )

    positive.append("Valid submission adaptation")

    changed = 0

    for original, mapped in zip(records, adapted):

        expected = copy.deepcopy(original)
        expected["group"] = GROUP_MAP[original["group"]]

        require(
            mapped == expected,
            "Unexpected record modification",
        )

        require(
            mapped is not original,
            "Original record reused",
        )

        changed += (
            original["group"] != mapped["group"]
        )

    require(
        changed == 25,
        "Unexpected group adaptation count",
    )

    positive.append("Exact record preservation")

    print("Original records preserved: 45/45")
    print("Random group labels adapted: 25/25")
    print("Named group labels unchanged: 20/20")

    print("\n=== FULL RESULTS INTEGRATION ===")

    pubs = []

    for record in records:

        setting = record["setting"]

        samples = (
            ["000", "111"] * 500
            if setting == "ZZZ"
            else ["000"] * 1000
            if setting == "XXX"
            else ["001"] * 1000
        )

        bits = BitArray.from_samples(
            samples, num_bits=3
        )

        pubs.append(
            SamplerPubResult(
                DataBin(c=bits)
            )
        )

    fixture = PrimitiveResult(pubs)

    # Confirm the original incompatibility.

    try:
        results.process_experiment_results(
            fixture, records
        )
    except RuntimeError as exc:
        require(
            "Unexpected experiment group" in str(exc),
            f"Unexpected baseline rejection: {exc}",
        )
        print("Original naming incompatibility reproduced")
    else:
        raise RuntimeError(
            "Expected naming incompatibility absent"
        )

    processed = results.process_experiment_results(
        fixture, adapted
    )

    require(
        processed["circuit_count"] == 45
        and processed["total_shots"] == 45000,
        "Integrated measurement inventory mismatch",
    )

    require(
        set(processed["groups"]) == set(results.GROUPS),
        "Integrated group inventory mismatch",
    )

    for group, analysis in processed["groups"].items():

        require(
            analysis["fidelity"] == 1.0,
            f"Ideal fidelity mismatch: {group}",
        )

        print(f"INTEGRATED GROUP PASS: {group}")

    for index, measurement in enumerate(
        processed["measurements"]
    ):

        require(
            measurement["submission_index"] == index
            and measurement["group"]
                == adapted[index]["group"]
            and measurement["setting"]
                == records[index]["setting"]
            and measurement["bitstrings"]
                == pubs[index].data.c.get_bitstrings(),
            "Integrated measurement binding mismatch",
        )

    positive.append("Full results integration")

    print("Integrated circuits: 45/45")
    print("Integrated raw measurements: 45000/45000")

    print("\n=== ADVERSARIAL ADAPTER TESTS ===")

    rejected(
        "Missing trusted fingerprint",
        records, None,
        "Invalid trusted submission fingerprint",
    )

    rejected(
        "Malformed trusted fingerprint",
        records, "z" * 64,
        "Invalid trusted submission fingerprint",
    )

    rejected(
        "Incorrect trusted fingerprint",
        records, "0" * 64,
        "Trusted submission fingerprint mismatch",
    )

    rejected(
        "Missing submission record",
        records[:-1], trusted_hash,
        "Invalid submission inventory",
    )

    rejected(
        "Extra submission record",
        records + [records[0]], trusted_hash,
        "Invalid submission inventory",
    )

    rejected(
        "Incorrect record container",
        tuple(records), trusted_hash,
        "Invalid submission inventory",
    )

    cases = (
        (
            "Invalid record type",
            None,
            "Invalid submission record",
        ),
        (
            "Incorrect submission index",
            {"submission_index": 1},
            "Submission index mismatch",
        ),
        (
            "Boolean submission index",
            {"submission_index": False},
            "Submission index mismatch",
        ),
        (
            "Unknown planner group",
            {"group": "unknown"},
            "Unexpected planner group",
        ),
        (
            "Already adapted group",
            {"group": "random01"},
            "Unexpected planner group",
        ),
        (
            "Unknown measurement setting",
            {"setting": "ZZX"},
            "Unexpected measurement setting",
        ),
    )

    for label, modification, message in cases:

        candidate = copy.deepcopy(records)

        if modification is None:
            candidate[0] = None
        else:
            candidate[0].update(modification)

        rejected(
            label, candidate, trusted_hash, message
        )

    candidate = copy.deepcopy(records)

    candidate[1]["group"] = candidate[0]["group"]
    candidate[1]["setting"] = candidate[0]["setting"]

    rejected(
        "Duplicate group-setting combination",
        candidate, trusted_hash,
        "Duplicate group-setting combination",
    )

    candidate = copy.deepcopy(records)
    candidate[0]["calibration_sha256"] = "b" * 64

    rejected(
        "Altered calibration evidence",
        candidate, trusted_hash,
        "Trusted submission fingerprint mismatch",
    )

    candidate = copy.deepcopy(records)
    candidate[0], candidate[1] = (
        candidate[1], candidate[0]
    )

    rejected(
        "Reordered submission records",
        candidate, trusted_hash,
        "Submission index mismatch",
    )

    candidate = copy.deepcopy(records)

    candidate[0], candidate[1] = (
        candidate[1], candidate[0]
    )

    for index, record in enumerate(candidate):
        record["submission_index"] = index

    rejected(
        "Reordered and reindexed records",
        candidate, trusted_hash,
        "Trusted submission fingerprint mismatch",
    )

    require(
        canonical(records) == original_bytes,
        "Original evidence changed during testing",
    )

    require(
        len(rejections) == 16,
        "Rejection test inventory mismatch",
    )

    require(
        len(positive) == 3,
        "Positive test inventory mismatch",
    )

finally:

    for path, original in protected.items():

        require(
            path.read_bytes() == original,
            f"Protected dependency changed: {path.name}",
        )

print("\n=== STEP 143A.3G.4B FINAL SUMMARY ===")
print("Planner-to-results incompatibility reproduced: PASS")
print("Group mappings: 9/9 MATCH")
print("Original submission records: 45/45 UNCHANGED")
print("Random group labels adapted: 25/25")
print("Named group labels unchanged: 20/20")
print("Submission order preservation: PASS")
print("Trusted submission fingerprint binding: PASS")
print("Integrated circuit results: 45/45")
print("Integrated synthetic measurements: 45000/45000")
print("Ideal group fidelities: 9/9 PASS")
print(f"Adapter rejection tests: {len(rejections)}/16 PASS")
print(f"Adapter positive tests: {len(positive)}/3 PASS")
print("Protected dependencies: 24/24 UNCHANGED")
print("IBM service instances created: 0")
print("Credentials requested: 0")
print("Permanent files intentionally created: 0")
print("Hardware jobs submitted: 0")
print("\nSUBMISSION RESULTS COMPATIBILITY PROTOTYPE: PASS")
