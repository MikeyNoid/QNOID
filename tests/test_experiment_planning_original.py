import hashlib
import json
import random
import copy
from pathlib import Path

print("=== STEP 143A.3F.5B - DETERMINISTIC SUBMISSION PLANNING ===")

root = Path.cwd()

def require(condition, message):
    if not condition:
        raise RuntimeError(message)

def digest(data):
    return hashlib.sha256(data).hexdigest()

pins = {
    "smartselect_v040_core.py":
        "cf1aadc5c15de369924a6521411b7b024a4c262d02f604ccdedcf9868097d62b",
    "tests/test_circuit_integration_original.py":
        "bc5806880acdca4a83b3507cc44672ed69f41891d948255a79de1d369e683fb4",
    "smartselect_v030.py":
        "e3fda77488367e76bad36b9072bcb42284074c9e08c3780db1680293edca49cb"
}

for name, expected in pins.items():
    require(
        digest((root / name).read_bytes()) == expected,
        f"Fingerprint mismatch: {name}"
    )
    print("PINNED FINGERPRINT MATCH:", name)

import smartselect_v040_core as ss

require(
    Path(ss.__file__).resolve()
    == root / "smartselect_v040_core.py",
    "Unexpected scientific core import"
)

GROUPS = (
    "default", "best", "worst", "native",
    "random_01", "random_02", "random_03",
    "random_04", "random_05"
)

SETTINGS = tuple(ss.SETTINGS)

require(len(SETTINGS) == 5, "Unexpected settings")

def canonical_json(record):
    return json.dumps(
        record,
        sort_keys=True,
        separators=(",", ":"),
        allow_nan=False
    ).encode("utf-8")

def build_submission_order(entries, seed):
    require(
        type(seed) is int and 0 <= seed < 2**64,
        "Invalid submission seed"
    )

    require(
        isinstance(entries, list) and len(entries) == 45,
        "Expected exactly 45 circuit entries"
    )

    expected = {
        (group, setting)
        for group in GROUPS
        for setting in SETTINGS
    }

    indexed = {}

    for entry in entries:
        require(
            isinstance(entry, tuple) and len(entry) == 2,
            "Invalid circuit entry"
        )

        record, circuit = entry

        require(
            isinstance(record, dict),
            "Invalid circuit evidence record"
        )

        group = record.get("group")
        setting = record.get("setting")

        require(
            isinstance(group, str)
            and isinstance(setting, str),
            "Invalid circuit identity"
        )

        identity = (group, setting)

        require(
            identity in expected,
            "Unexpected circuit identity"
        )

        require(
            identity not in indexed,
            "Duplicate circuit identity"
        )

        require(
            "submission_index" not in record,
            "Submission index already present"
        )

        require(
            circuit is not None,
            "Missing circuit object"
        )

        indexed[identity] = (record, circuit)

    require(
        set(indexed) == expected,
        "Incomplete circuit identity inventory"
    )

    identities = sorted(indexed)
    random.Random(seed).shuffle(identities)

    ordered = []

    for index, identity in enumerate(identities):
        record, circuit = indexed[identity]
        evidence = copy.deepcopy(record)
        evidence["submission_index"] = index
        ordered.append((evidence, circuit))

    return ordered

def submission_fingerprint(ordered):
    return digest(
        canonical_json(
            [record for record, circuit in ordered]
        )
    )

checks = []

def check(condition, description):
    require(condition, description)
    checks.append(description)
    print(f"PASS {len(checks):03d}: {description}")

def rejected(function, expected, description):
    try:
        function()
    except RuntimeError as error:
        require(
            str(error) == expected,
            f"Unexpected rejection: {error}"
        )
        check(True, description)
    else:
        raise RuntimeError(
            f"Expected rejection missing: {description}"
        )

try:
    print()
    print("=== SYNTHETIC PLANNING TESTS ===")

    selection_seed = 5012
    submission_seed = 15012

    entries = [
        (
            {
                "group": group,
                "setting": setting,
                "synthetic": True
            },
            object()
        )
        for group in GROUPS
        for setting in SETTINGS
    ]

    original_records = copy.deepcopy(
        [record for record, circuit in entries]
    )

    ordered = build_submission_order(
        entries, submission_seed
    )

    repeated = build_submission_order(
        entries, submission_seed
    )

    reversed_input = build_submission_order(
        list(reversed(entries)), submission_seed
    )

    alternative = build_submission_order(
        entries, submission_seed + 1
    )

    check(len(ordered) == 45,
          "Exactly 45 ordered circuits")

    check(
        [r["submission_index"] for r, c in ordered]
        == list(range(45)),
        "Sequential zero-based submission indices"
    )

    check(
        len({(r["group"], r["setting"])
             for r, c in ordered}) == 45,
        "All circuit identities unique"
    )

    check(
        {r["group"] for r, c in ordered} == set(GROUPS),
        "All nine groups represented"
    )

    check(
        all(
            {r["setting"] for r, c in ordered
             if r["group"] == group} == set(SETTINGS)
            for group in GROUPS
        ),
        "All five settings represented per group"
    )

    check(ordered == repeated,
          "Same seed reproduces exact ordering")

    check(ordered == reversed_input,
          "Ordering independent of input order")

    check(ordered != alternative,
          "Alternative test seed changes ordering")

    check(
        selection_seed != submission_seed,
        "Separate selection and submission seeds"
    )

    lookup = {
        (r["group"], r["setting"]): c
        for r, c in entries
    }

    check(
        all(
            c is lookup[(r["group"], r["setting"])]
            for r, c in ordered
        ),
        "Every circuit remains attached to its evidence"
    )

    check(
        [r for r, c in entries] == original_records,
        "Original evidence records unchanged"
    )

    fingerprint = submission_fingerprint(ordered)

    check(
        fingerprint == submission_fingerprint(repeated),
        "Repeated submission fingerprint identical"
    )

    check(
        fingerprint ==
        submission_fingerprint(reversed_input),
        "Reversed input fingerprint identical"
    )

    check(
        fingerprint != submission_fingerprint(alternative),
        "Alternative ordering fingerprint differs"
    )

    encoded = canonical_json([r for r, c in ordered])

    check(
        json.loads(encoded) == [r for r, c in ordered],
        "Submission evidence JSON round trip"
    )

    print()
    print("=== ADVERSARIAL PLANNING TESTS ===")

    rejected(
        lambda: build_submission_order(
            entries[:-1], submission_seed
        ),
        "Expected exactly 45 circuit entries",
        "Missing circuit rejected"
    )

    rejected(
        lambda: build_submission_order(
            entries + [entries[0]], submission_seed
        ),
        "Expected exactly 45 circuit entries",
        "Excess circuit rejected"
    )

    rejected(
        lambda: build_submission_order(
            entries[:-1] + [entries[0]], submission_seed
        ),
        "Duplicate circuit identity",
        "Duplicate circuit rejected"
    )

    invalid = list(entries)
    invalid[0] = (
        {**entries[0][0], "group": "unknown"},
        entries[0][1]
    )

    rejected(
        lambda: build_submission_order(
            invalid, submission_seed
        ),
        "Unexpected circuit identity",
        "Unexpected group rejected"
    )

    invalid = list(entries)
    invalid[0] = (
        {**entries[0][0], "setting": "YYY"},
        entries[0][1]
    )

    rejected(
        lambda: build_submission_order(
            invalid, submission_seed
        ),
        "Unexpected circuit identity",
        "Unexpected setting rejected"
    )

    invalid = list(entries)
    invalid[0] = (entries[0][0], None)

    rejected(
        lambda: build_submission_order(
            invalid, submission_seed
        ),
        "Missing circuit object",
        "Missing circuit object rejected"
    )

    invalid = list(entries)
    invalid[0] = (
        {**entries[0][0], "submission_index": 0},
        entries[0][1]
    )

    rejected(
        lambda: build_submission_order(
            invalid, submission_seed
        ),
        "Submission index already present",
        "Pre-existing submission index rejected"
    )

    for seed in (True, -1, 1.5, "15012", 2**64):
        rejected(
            lambda: build_submission_order(entries, seed),
            "Invalid submission seed",
            f"Invalid seed rejected: {seed!r}"
        )

    print()
    print("=== COMPLETE SUBMISSION ORDER ===")

    for record, circuit in ordered:
        print(
            "SUBMISSION RECORD:",
            json.dumps(record, sort_keys=True)
        )

    print("Selection seed:", selection_seed)
    print("Submission seed:", submission_seed)
    print("Submission evidence SHA256:", fingerprint)

    require(
        len(checks) == 27,
        f"Unexpected check inventory: {len(checks)}"
    )

finally:
    print()
    print("=== FINAL SOURCE INTEGRITY ===")

    for name, expected in pins.items():
        require(
            digest((root / name).read_bytes()) == expected,
            f"Protected source changed: {name}"
        )
        print("UNCHANGED:", name)

print()
print("=== STEP 143A.3F.5B FINAL SUMMARY ===")
print("Planning checks:", f"{len(checks)}/27")
print("Comparison groups: 9")
print("Ordered circuit identities: 45")
print("Submission indices: 0 through 44")
print("Planned shots per circuit: 1000")
print("Planned total measurements: 45000")
print("Protected sources unchanged: 3/3")
print("Files intentionally created: 0")
print("Hardware jobs submitted: 0")
print("DETERMINISTIC SUBMISSION PLANNING: PASS")
