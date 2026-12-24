"""Permanent Experiment 012 measurement and compatibility regression.

Validates original hardware evidence without submitting new jobs.
All observed socket operations remain blocked.
This is not an operating-system security sandbox.
"""

import copy
import hashlib
import json
import sys
import traceback
from collections import Counter
from itertools import product
from pathlib import Path

sys.dont_write_bytecode = True

HARDWARE_AUTHORIZED = False
SECURITY_SANDBOX = False

MANIFEST_SHA256 = (
    "4f10e5902f0fef6ebf8e0c29e6acf99f07aebeace82b3e138128b842ebfb66f8"
)

def require(condition, message):
    if not condition:
        raise RuntimeError(message)

def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def canonical_hash(value):

    raw = json.dumps(
        value,
        sort_keys=True,
        separators=(",", ":"),
        ensure_ascii=True,
        allow_nan=False
    ).encode("utf-8")

    return hashlib.sha256(raw).hexdigest()

def classify(event, phase, frames):

    if (
        event != "socket.gethostname"
        or phase != "Core import"
    ):
        return "UNEXPECTED"

    normalized = [
        (name.replace("\\", "/").lower(), function)
        for name, function in frames
    ]

    numpy_origin = any(
        name.endswith("/numpy/testing/_private/utils.py")
        and function == "<module>"
        for name, function in normalized
    )

    platform_machine = any(
        name.endswith("/platform.py")
        and function == "machine"
        for name, function in normalized
    )

    platform_node = any(
        name.endswith("/platform.py")
        and function == "_node"
        for name, function in normalized
    )

    if numpy_origin and platform_machine and platform_node:
        return "LOCAL_NUMPY_PLATFORM_PROBE"

    return "UNEXPECTED"

def run_regression(root, manifest):

    root = Path(root).resolve(strict=True)
    manifest = Path(manifest).resolve(strict=True)

    require(
        digest(manifest) == MANIFEST_SHA256,
        "Manifest authentication failed"
    )

    baseline = json.loads(manifest.read_bytes())["files"]

    required = (
        "smartselect_v040_core.py",
        "smartselect_v040_compatibility.py",
        "experiment_012_hardware/evidence/plan.json",
        "experiment_012_hardware/execution/RESULTS.json"
    )

    for name in required:

        expected = baseline[name]["sha256"]

        require(
            len(expected) == 64
            and all(c in "0123456789abcdef" for c in expected),
            "Invalid authenticated fingerprint"
        )

        require(
            digest(root / name) == expected,
            "Authenticated file mismatch: " + name
        )

    print("Operational and evidence fingerprints: 4/4 MATCH")

    frames = [
        ("numpy/testing/_private/utils.py", "<module>"),
        ("Lib/platform.py", "machine"),
        ("Lib/platform.py", "_node")
    ]

    cases = [
        (
            "socket.gethostname",
            "Core import",
            frames,
            "LOCAL_NUMPY_PLATFORM_PROBE"
        ),
        (
            "socket.connect",
            "Core import",
            frames,
            "UNEXPECTED"
        ),
        (
            "socket.getaddrinfo",
            "Core import",
            frames,
            "UNEXPECTED"
        ),
        (
            "socket.gethostname",
            "Evidence replay",
            frames,
            "UNEXPECTED"
        ),
        (
            "socket.gethostname",
            "Core import",
            frames[1:],
            "UNEXPECTED"
        ),
        (
            "socket.gethostname",
            "Core import",
            frames[:1],
            "UNEXPECTED"
        )
    ]

    # Include directory prefixes matching actual stack paths.
    for event, phase, stack, expected in cases:

        stack = [
            ("/verified/" + name, function)
            for name, function in stack
        ]

        require(
            classify(event, phase, stack) == expected,
            "Activity classification self-test failed"
        )

    print("Activity classification self-tests: 6/6 PASS")

    activity = []
    phase = "Guard self-test"

    def audit(event, args):

        if event.startswith("socket."):

            stack = traceback.extract_stack()[:-1]

            category = classify(
                event,
                phase,
                [(f.filename, f.name) for f in stack]
            )

            activity.append((phase, event, category))

            print(
                "BLOCKED:", phase, event, category,
                flush=True
            )

            print(
                "".join(traceback.format_list(stack[-20:])),
                flush=True
            )

            raise PermissionError(
                "Socket operation forbidden: " + event
            )

    sys.addaudithook(audit)

    try:
        sys.audit("socket.connect", None, None)
    except PermissionError:

        require(
            activity == [
                ("Guard self-test", "socket.connect", "UNEXPECTED")
            ],
            "Network guard self-test failed"
        )

    else:
        raise RuntimeError("Network guard inactive")

    activity.clear()

    print("Network guard self-test: PASS")

    sys.path.insert(0, str(root))

    phase = "Core import"

    import smartselect_v040_core as core

    phase = "Compatibility import"

    import smartselect_v040_compatibility as compatibility

    require(
        Path(core.__file__).resolve()
        == root / required[0],
        "Unexpected core import location"
    )

    require(
        Path(compatibility.__file__).resolve()
        == root / required[1],
        "Unexpected compatibility import location"
    )

    expected_activity = [
        (
            "Core import",
            "socket.gethostname",
            "LOCAL_NUMPY_PLATFORM_PROBE"
        )
    ]

    require(
        activity == expected_activity,
        "Unexpected import activity: " + repr(activity)
    )

    print("Expected local import probe: BLOCKED")

    phase = "Evidence replay"

    plan = json.loads(
        (root / required[2]).read_bytes()
    )

    results = json.loads(
        (root / required[3]).read_bytes()
    )

    records = plan["submission_records"]
    measurements = results["results"]["measurements"]

    require(
        len(records) == len(measurements) == 45,
        "Unexpected circuit count"
    )

    require(
        {m["submission_index"] for m in measurements}
        == set(range(45)),
        "Invalid measurement indices"
    )

    original_records = copy.deepcopy(records)
    original_measurements = copy.deepcopy(measurements)

    outcomes = [
        "".join(bits)
        for bits in product("01", repeat=3)
    ]

    total = 0
    zeros = []

    for measurement in measurements:

        counts = measurement["counts"]
        bits = measurement["bitstrings"]
        shots = measurement["shots"]

        require(
            type(shots) is int and shots == 1000,
            "Unexpected shot count"
        )

        actual = core.validate_measurement(
            counts, bits, shots
        )

        reconstructed = Counter(bits)

        expected = {
            outcome: reconstructed.get(outcome, 0)
            for outcome in outcomes
        }

        require(
            actual == expected,
            "Independent count reconstruction mismatch"
        )

        for outcome, count in counts.items():

            if count == 0:

                zeros.append((
                    measurement["submission_index"],
                    measurement["group"],
                    measurement["setting"],
                    outcome
                ))

        total += shots

    require(total == 45000, "Total shot mismatch")

    require(
        zeros == [(4, "random02", "ZZZ", "010")],
        "Unexpected zero-count evidence"
    )

    print("Actual measurement validator: 45/45 PASS")
    print("Raw measurements evaluated: 45000/45000")
    print("Independent normalized counts: 45/45 MATCH")

    edge = next(
        m for m in measurements
        if m["submission_index"] == 4
    )

    explicit = copy.deepcopy(edge["counts"])

    omitted = {
        key: value
        for key, value in explicit.items()
        if value != 0
    }

    normalized = {
        outcome: explicit.get(outcome, 0)
        for outcome in outcomes
    }

    expected = {
        outcome: Counter(edge["bitstrings"]).get(outcome, 0)
        for outcome in outcomes
    }

    for name, counts in (
        ("Explicit zero", explicit),
        ("Omitted zero", omitted),
        ("Fully normalized", normalized)
    ):

        require(
            core.validate_measurement(
                counts,
                edge["bitstrings"],
                edge["shots"]
            ) == expected,
            "Zero-count equivalence failed: " + name
        )

        print("PASS:", name)

    print("Zero-count equivalence: 3/3 PASS")

    phase = "Negative measurement tests"

    valid = {"000": 1, "111": 1}
    bits = ["000", "111"]

    negatives = [
        (
            "Negative count",
            {"000": 2, "111": 1, "010": -1},
            bits, 2, "Invalid outcome count"
        ),
        (
            "Boolean count",
            {"000": True, "111": 1},
            bits, 2, "Invalid outcome count"
        ),
        (
            "Floating-point count",
            {"000": 1.0, "111": 1},
            bits, 2, "Invalid outcome count"
        ),
        (
            "Invalid zero-count outcome",
            {"000": 1, "111": 1, "222": 0},
            bits, 2, "Invalid count outcome"
        ),
        (
            "Invalid raw bitstring",
            valid, ["000", "222"], 2,
            "Invalid raw bitstring"
        ),
        (
            "Boolean shot count",
            valid, bits, True, "Invalid shot count"
        ),
        (
            "Raw shot count mismatch",
            valid, bits, 3, "Raw shot count mismatch"
        ),
        (
            "Reported shot count mismatch",
            {"000": 1}, bits, 2,
            "Reported shot count mismatch"
        ),
        (
            "Counts disagree with raw evidence",
            {"000": 2}, bits, 2,
            "Counts and raw bitstrings disagree"
        ),
        (
            "Invalid counts container",
            [1, 1], bits, 2,
            "Counts must be a dictionary"
        ),
        (
            "Invalid bitstrings container",
            valid, tuple(bits), 2,
            "Bitstrings must be a list"
        )
    ]

    for name, counts, raw, shots, message in negatives:

        counts, raw = copy.deepcopy((counts, raw))
        snapshot = copy.deepcopy((counts, raw, shots))

        try:

            core.validate_measurement(counts, raw, shots)

        except RuntimeError as error:

            require(
                str(error) == message,
                "Unexpected rejection reason: "
                + name + " | " + str(error)
            )

            require(
                (counts, raw, shots) == snapshot,
                "Rejected measurement mutated"
            )

            print("PASS:", name)

        else:
            raise RuntimeError("Invalid measurement accepted: " + name)

    print("Negative measurement regressions: 11/11 PASS")

    phase = "Group adapter replay"

    submission_hash = plan["submission_sha256"]

    require(
        canonical_hash(records) == submission_hash,
        "Independent submission fingerprint mismatch"
    )

    require(
        results["submission_sha256"] == submission_hash,
        "Results submission binding mismatch"
    )

    adapted = compatibility.adapt_submission_records(
        records, submission_hash
    )

    require(len(adapted) == 45, "Adapted record count mismatch")

    mapping = {
        "best": "best",
        "default": "default",
        "native": "native",
        "worst": "worst",
        **{
            "random_" + str(i).zfill(2):
            "random" + str(i).zfill(2)
            for i in range(1, 6)
        }
    }

    by_index = {
        m["submission_index"]: m
        for m in measurements
    }

    changed = 0
    unchanged = 0

    for original, mapped in zip(records, adapted):

        expected = copy.deepcopy(original)

        expected["group"] = mapping[original["group"]]

        require(
            mapped == expected,
            "Unexpected adapter modification"
        )

        measured = by_index[mapped["submission_index"]]

        require(
            mapped["group"] == measured["group"]
            and mapped["setting"] == measured["setting"],
            "Recovered measurement binding mismatch"
        )

        if original["group"] != mapped["group"]:
            changed += 1
        else:
            unchanged += 1

    require(
        changed == 25 and unchanged == 20,
        "Unexpected group mapping totals"
    )

    print("Actual group adapter replay: 45/45 PASS")
    print("Adapted group labels: 25/25 MATCH")
    print("Unchanged group labels: 20/20 MATCH")

    phase = "Negative adapter tests"

    invalid_cases = [
        (
            "Incorrect submission fingerprint",
            copy.deepcopy(records),
            "0" * 64
        )
    ]

    def add_case(name, candidate):

        invalid_cases.append((
            name,
            candidate,
            canonical_hash(candidate)
        ))

    add_case(
        "Missing submission record",
        copy.deepcopy(records[:-1])
    )

    bad = copy.deepcopy(records)
    bad[0]["group"] = "unknown_group"
    add_case("Unknown group", bad)

    bad = copy.deepcopy(records)
    bad[0]["setting"] = "INVALID"
    add_case("Invalid setting", bad)

    bad = copy.deepcopy(records)
    bad[0]["submission_index"] = True
    add_case("Boolean index", bad)

    bad = copy.deepcopy(records)
    bad[1]["submission_index"] = bad[0]["submission_index"]
    add_case("Duplicate index", bad)

    bad = copy.deepcopy(records)
    bad[1]["group"] = bad[0]["group"]
    bad[1]["setting"] = bad[0]["setting"]
    add_case("Duplicate group-setting pair", bad)

    for name, candidate, supplied_hash in invalid_cases:

        snapshot = copy.deepcopy(candidate)

        try:

            compatibility.adapt_submission_records(
                candidate,
                supplied_hash
            )

        except (RuntimeError, ValueError) as error:

            require(
                candidate == snapshot,
                "Rejected submission mutated"
            )

            print("PASS:", name, "|", str(error))

        else:
            raise RuntimeError("Invalid submission accepted: " + name)

    print("Negative adapter regressions: 7/7 PASS")

    require(
        records == original_records,
        "Original submission records mutated"
    )

    require(
        measurements == original_measurements,
        "Original measurement records mutated"
    )

    require(
        activity == expected_activity,
        "Unexpected socket activity: " + repr(activity)
    )

    for name in required:

        require(
            digest(root / name) == baseline[name]["sha256"],
            "Protected file changed: " + name
        )

    print("Original measurement and submission inputs unchanged: PASS")
    print("Operational and evidence fingerprints: 4/4 MATCH")
    print("Unexpected socket activity: 0")
    print("PERMANENT MEASUREMENT AND COMPATIBILITY REGRESSION: PASS")

if __name__ == "__main__":

    require(
        len(sys.argv) == 3,
        "Expected project root and authenticated manifest"
    )

    run_regression(sys.argv[1], sys.argv[2])
