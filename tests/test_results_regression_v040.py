# QNOID SmartSelect v0.4.0 results regression
# Synthetic measurement controls only.
# Run from the QNOID project root.
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import smartselect_v040_results as extracted_results

import hashlib
import tempfile
from pathlib import Path
from collections import Counter

import numpy as np

from qiskit.primitives.containers import (
    BitArray,
    DataBin,
    PrimitiveResult,
    SamplerPubResult,
)

def require(condition, message):
    if not condition:
        raise RuntimeError(message)

def digest(payload):
    return hashlib.sha256(payload).hexdigest()

print("=== STEP 143A.3G.3B ===")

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
        f"Dependency mismatch: {name}",
    )

    require(
        sidecar_payload ==
        f"{expected}  {path.name}\n".encode("ascii"),
        f"Sidecar mismatch: {name}",
    )

    protected[path] = payload
    protected[sidecar] = sidecar_payload

require(
    len(protected) == 18,
    "Protected inventory mismatch",
)

print("Permanent dependencies: 18/18 MATCH")

import smartselect_v040_core as core

require(
    Path(core.__file__).resolve() ==
    root / "smartselect_v040_core.py",
    "Scientific core import mismatch",
)

SETTINGS = extracted_results.SETTINGS
SHOTS = extracted_results.SHOTS

original_core_functions = {
    name: getattr(core, name)
    for name in (
        "validate_measurement",
        "extract_measurement",
        "favourable",
        "analyse",
        "interval",
        "random_mean",
        "compare",
    )
}

extract_pub_measurement = extracted_results.extract_pub_measurement

def make_pub(samples, width=3, register="c"):

    bits = BitArray.from_samples(
        samples,
        num_bits=width,
    )

    return SamplerPubResult(
        DataBin(**{register: bits})
    )

rejections = []
positive = []

def expect_rejection(label, operation, expected):

    try:
        operation()

    except RuntimeError as exc:

        require(
            expected in str(exc),
            f"Unexpected rejection for {label}: {exc}",
        )

        rejections.append(label)
        print(f"REJECTED: {label}: {exc}")

    else:

        raise RuntimeError(
            f"Invalid input accepted: {label}"
        )

try:

    print("\n=== POSITIVE MEASUREMENT CONTROLS ===")

    samples_by_setting = {
        "ZZZ": ["000"] * 500 + ["111"] * 500,
        "XXX": ["000", "011", "101", "110"] * 250,
        "XYY": ["001", "010", "100", "111"] * 250,
        "YXY": ["001", "010", "100", "111"] * 250,
        "YYX": ["001", "010", "100", "111"] * 250,
    }

    for setting in SETTINGS:

        samples = samples_by_setting[setting]

        result = extract_pub_measurement(
            make_pub(samples),
            setting,
            SHOTS,
        )

        require(
            result["shots"] == SHOTS,
            "Positive shot count mismatch",
        )

        require(
            result["bitstrings"] == samples,
            "Raw bitstring order changed",
        )

        require(
            result["successes"] == SHOTS,
            "Ideal favourable outcome mismatch",
        )

        require(
            result["success_probability"] == 1.0,
            "Ideal success probability mismatch",
        )

        positive.append(setting)

        print(f"IDEAL CONTROL PASS: {setting}")

    mixed = ["000"] * 700 + ["001"] * 300

    mixed_result = extract_pub_measurement(
        make_pub(mixed),
        "ZZZ",
        SHOTS,
    )

    require(
        mixed_result["successes"] == 700,
        "Mixed measurement success mismatch",
    )

    require(
        mixed_result["success_probability"] == 0.7,
        "Mixed measurement probability mismatch",
    )

    require(
        mixed_result["bitstrings"] == mixed,
        "Mixed measurement order mismatch",
    )

    positive.append("mixed")

    print("MIXED CONTROL PASS: 700/1000")

    uniform = [
        format(value, "03b")
        for value in range(8)
    ] * 125

    uniform_result = extract_pub_measurement(
        make_pub(uniform),
        "XXX",
        SHOTS,
    )

    require(
        uniform_result["successes"] == 500,
        "Uniform measurement parity mismatch",
    )

    require(
        all(
            value == 125
            for value in uniform_result["counts"].values()
        ),
        "Uniform outcome inventory mismatch",
    )

    positive.append("uniform")

    print("UNIFORM CONTROL PASS: 500/1000")

    valid_pub = make_pub(["000"] * SHOTS)

    print("\n=== INPUT BOUNDARY SAFEGUARDS ===")

    expect_rejection(
        "Invalid setting",
        lambda: extract_pub_measurement(
            valid_pub, "ZZ", SHOTS
        ),
        "Invalid measurement setting",
    )

    expect_rejection(
        "Incorrect requested shots",
        lambda: extract_pub_measurement(
            valid_pub, "ZZZ", 999
        ),
        "Unexpected experiment shot count",
    )

    expect_rejection(
        "Boolean requested shots",
        lambda: extract_pub_measurement(
            valid_pub, "ZZZ", True
        ),
        "Unexpected experiment shot count",
    )

    expect_rejection(
        "Incorrect PUB type",
        lambda: extract_pub_measurement(
            {}, "ZZZ", SHOTS
        ),
        "Unexpected PUB result type",
    )

    expect_rejection(
        "Incorrect register name",
        lambda: extract_pub_measurement(
            make_pub(
                ["000"] * SHOTS,
                register="meas",
            ),
            "ZZZ",
            SHOTS,
        ),
        "Unexpected classical register inventory",
    )

    expect_rejection(
        "Missing register",
        lambda: extract_pub_measurement(
            SamplerPubResult(DataBin()),
            "ZZZ",
            SHOTS,
        ),
        "Unexpected classical register inventory",
    )

    bits = BitArray.from_samples(
        ["000"] * SHOTS,
        num_bits=3,
    )

    extra_register = SamplerPubResult(
        DataBin(c=bits, extra=bits)
    )

    expect_rejection(
        "Extra classical register",
        lambda: extract_pub_measurement(
            extra_register, "ZZZ", SHOTS
        ),
        "Unexpected classical register inventory",
    )

    expect_rejection(
        "Two-bit register",
        lambda: extract_pub_measurement(
            make_pub(["00"] * SHOTS, width=2),
            "ZZZ",
            SHOTS,
        ),
        "Unexpected measurement bit width",
    )

    expect_rejection(
        "Four-bit register",
        lambda: extract_pub_measurement(
            make_pub(["0000"] * SHOTS, width=4),
            "ZZZ",
            SHOTS,
        ),
        "Unexpected measurement bit width",
    )

    expect_rejection(
        "Missing measurement shot",
        lambda: extract_pub_measurement(
            make_pub(["000"] * 999),
            "ZZZ",
            SHOTS,
        ),
        "Unexpected BitArray shot count",
    )

    expect_rejection(
        "Extra measurement shot",
        lambda: extract_pub_measurement(
            make_pub(["000"] * 1001),
            "ZZZ",
            SHOTS,
        ),
        "Unexpected BitArray shot count",
    )

    array = np.stack(
        [bits.array, bits.array],
        axis=0,
    )

    shaped_bits = BitArray(array, num_bits=3)

    shaped_pub = SamplerPubResult(
        DataBin(shape=(2,), c=shaped_bits)
    )

    expect_rejection(
        "Nonscalar measurement result",
        lambda: extract_pub_measurement(
            shaped_pub, "ZZZ", SHOTS
        ),
        "Unexpected measurement data shape",
    )

    invalid_register = SamplerPubResult(
        DataBin(c=np.zeros(SHOTS, dtype=np.uint8))
    )

    expect_rejection(
        "Incorrect classical register type",
        lambda: extract_pub_measurement(
            invalid_register, "ZZZ", SHOTS
        ),
        "Unexpected classical register type",
    )

    print("\n=== RAW EVIDENCE CONSISTENCY SAFEGUARDS ===")

    raw = ["000"] * SHOTS

    expect_rejection(
        "Counts disagree with raw evidence",
        lambda: core.extract_measurement(
            "ZZZ", {"111": SHOTS}, raw, SHOTS
        ),
        "Counts and raw bitstrings disagree",
    )

    expect_rejection(
        "Incorrect reported count total",
        lambda: core.extract_measurement(
            "ZZZ", {"000": 999}, raw, SHOTS
        ),
        "Reported shot count mismatch",
    )

    expect_rejection(
        "Invalid raw bitstring",
        lambda: core.extract_measurement(
            "ZZZ",
            {"000": SHOTS},
            ["000"] * 999 + ["002"],
            SHOTS,
        ),
        "Invalid raw bitstring",
    )

    expect_rejection(
        "Invalid count outcome",
        lambda: core.extract_measurement(
            "ZZZ", {"002": SHOTS}, raw, SHOTS
        ),
        "Invalid count outcome",
    )

    expect_rejection(
        "Boolean outcome count",
        lambda: core.extract_measurement(
            "ZZZ",
            {"000": 999, "111": True},
            raw,
            SHOTS,
        ),
        "Invalid outcome count",
    )

    expect_rejection(
        "Negative outcome count",
        lambda: core.extract_measurement(
            "ZZZ",
            {"000": 1001, "111": -1},
            raw,
            SHOTS,
        ),
        "Invalid outcome count",
    )

    require(
        len(rejections) == 19,
        "Rejection inventory mismatch",
    )

    require(
        len(positive) == 7,
        "Positive inventory mismatch",
    )

finally:

    for path, original in protected.items():

        require(
            path.read_bytes() == original,
            f"Protected dependency changed: {path.name}",
        )

    for name, original in original_core_functions.items():

        require(
            getattr(core, name) is original,
            f"Scientific core function changed: {name}",
        )

print("\n=== STEP 143A.3G.3B FINAL SUMMARY ===")
print("Qiskit measurement container integration: PASS")
print("Ideal measurement settings: 5/5 PASS")
print("Mixed measurement control: PASS")
print("Uniform measurement control: PASS")
print("Positive measurement tests: 7/7 PASS")
print("Input boundary rejection tests: 13/13 PASS")
print("Raw evidence rejection tests: 6/6 PASS")
print("Total rejection tests: 19/19 PASS")
print("Raw bitstring order preservation: PASS")
print("Scientific core functions: 7/7 UNCHANGED")
print("Protected dependencies: 18/18 UNCHANGED")
print("IBM service instances created: 0")
print("Credentials requested: 0")
print("Permanent files intentionally created: 0")
print("Hardware jobs submitted: 0")
print("\nMEASUREMENT EXTRACTION PROTOTYPE: PASS")


import copy

print("\n=== STEP 143A.3G.3C ===")

GROUPS = extracted_results.GROUPS

CIRCUIT_COUNT = extracted_results.CIRCUIT_COUNT
TOTAL_SHOTS = extracted_results.TOTAL_SHOTS

process_experiment_results = extracted_results.process_experiment_results

def make_experiment_fixture(probabilities):

    records = []
    pubs = []

    for group in GROUPS:

        successes = probabilities[group]

        for setting in SETTINGS:

            good = (
                "001"
                if setting in ("XYY", "YXY", "YYX")
                else "000"
            )

            bad = (
                "000"
                if setting in ("XYY", "YXY", "YYX")
                else "001"
            )

            samples = (
                [good] * successes
                + [bad] * (SHOTS - successes)
            )

            records.append({
                "submission_index": len(records),
                "group": group,
                "setting": setting,
            })

            pubs.append(make_pub(samples))

    return PrimitiveResult(pubs), records

batch_rejections = []
batch_positive = []

def expect_batch_rejection(label, operation, expected):

    try:

        operation()

    except RuntimeError as exc:

        require(
            expected in str(exc),
            f"Unexpected rejection for {label}: {exc}",
        )

        batch_rejections.append(label)

        print(f"REJECTED: {label}: {exc}")

    else:

        raise RuntimeError(
            f"Invalid experiment accepted: {label}"
        )

try:

    print("\n=== IDEAL EXPERIMENT CONTROL ===")

    ideal_result, ideal_records = (
        make_experiment_fixture({
            group: 1000
            for group in GROUPS
        })
    )

    ideal = process_experiment_results(
        ideal_result,
        ideal_records,
    )

    require(
        ideal["circuit_count"] == 45,
        "Ideal circuit count mismatch",
    )

    require(
        ideal["total_shots"] == 45000,
        "Ideal measurement count mismatch",
    )

    require(
        len(ideal["groups"]) == 9,
        "Ideal group count mismatch",
    )

    for group in GROUPS:

        require(
            abs(
                ideal["groups"][group]["fidelity"] - 1.0
            ) < 1e-12,
            f"Ideal fidelity mismatch: {group}",
        )

        require(
            ideal["groups"][group]["entanglement"] is True,
            f"Ideal entanglement mismatch: {group}",
        )

    for comparison in ideal["comparisons"].values():

        require(
            abs(comparison["difference"]) < 1e-12,
            "Ideal comparison mismatch",
        )

        require(
            not comparison["positive"]
            and not comparison["negative"],
            "False significant ideal difference",
        )

    batch_positive.append("ideal")

    print("IDEAL EXPERIMENT PASS: 45000 measurements")
    print("IDEAL GROUP FIDELITIES: 9/9 equal to 1.0")

    print("\n=== DIFFERENTIATED EXPERIMENT CONTROL ===")

    probabilities = {
        "default": 800,
        "native": 850,
        "best": 980,
        "worst": 400,
        "random01": 700,
        "random02": 750,
        "random03": 800,
        "random04": 850,
        "random05": 900,
    }

    mixed_result, mixed_records = (
        make_experiment_fixture(probabilities)
    )

    mixed = process_experiment_results(
        mixed_result,
        mixed_records,
    )

    for group, successes in probabilities.items():

        expected = (
            1.5 * successes / SHOTS - 0.5
        )

        observed = mixed["groups"][group]["fidelity"]

        require(
            abs(observed - expected) < 1e-12,
            f"Mixed fidelity mismatch: {group}",
        )

        print(
            f"GROUP PASS: {group}: "
            f"fidelity={observed:.6f}"
        )

    require(
        abs(
            mixed["random_mean"]["fidelity"] - 0.7
        ) < 1e-12,
        "Random mean fidelity mismatch",
    )

    require(
        abs(
            mixed["comparisons"]["best_vs_default"]
            ["difference"] - 0.27
        ) < 1e-12,
        "Best-default difference mismatch",
    )

    require(
        all(
            comparison["positive"] is True
            for comparison in mixed["comparisons"].values()
        ),
        "Expected positive comparison missing",
    )

    batch_positive.append("differentiated")

    print("DIFFERENTIATED EXPERIMENT PASS")
    print("STATISTICAL COMPARISONS: 4/4 PASS")

    print("\n=== SHUFFLED SUBMISSION ORDER CONTROL ===")

    order = list(range(CIRCUIT_COUNT))
    order = order[::2] + order[1::2]

    shuffled_records = []

    for index, original_index in enumerate(order):

        record = copy.deepcopy(
            mixed_records[original_index]
        )

        record["submission_index"] = index

        shuffled_records.append(record)

    shuffled_result = PrimitiveResult([
        mixed_result[index]
        for index in order
    ])

    shuffled = process_experiment_results(
        shuffled_result,
        shuffled_records,
    )

    require(
        shuffled["groups"] == mixed["groups"],
        "Submission order changed group statistics",
    )

    require(
        shuffled["comparisons"] == mixed["comparisons"],
        "Submission order changed comparisons",
    )

    for index, original_index in enumerate(order):

        require(
            shuffled["measurements"][index]["bitstrings"]
            ==
            mixed["measurements"][original_index]["bitstrings"],
            "Raw measurement order binding mismatch",
        )

    batch_positive.append("shuffled")

    print("SHUFFLED SUBMISSION ORDER: PASS")

    print("\n=== EXPERIMENT BOUNDARY SAFEGUARDS ===")

    expect_batch_rejection(
        "Invalid experiment result type",
        lambda: process_experiment_results(
            [], ideal_records
        ),
        "Unexpected experiment result type",
    )

    expect_batch_rejection(
        "Missing circuit result",
        lambda: process_experiment_results(
            PrimitiveResult(list(ideal_result)[:-1]),
            ideal_records,
        ),
        "Unexpected experiment result count",
    )

    expect_batch_rejection(
        "Extra circuit result",
        lambda: process_experiment_results(
            PrimitiveResult(
                list(ideal_result) + [ideal_result[0]]
            ),
            ideal_records,
        ),
        "Unexpected experiment result count",
    )

    expect_batch_rejection(
        "Missing submission record",
        lambda: process_experiment_results(
            ideal_result, ideal_records[:-1]
        ),
        "Unexpected submission record count",
    )

    expect_batch_rejection(
        "Extra submission record",
        lambda: process_experiment_results(
            ideal_result,
            ideal_records + [ideal_records[0]],
        ),
        "Unexpected submission record count",
    )

    expect_batch_rejection(
        "Incorrect submission record container",
        lambda: process_experiment_results(
            ideal_result, tuple(ideal_records)
        ),
        "Unexpected submission record count",
    )

    mutations = (
        (
            "Incorrect submission index",
            "submission_index",
            1,
            "Submission index mismatch",
        ),
        (
            "Boolean submission index",
            "submission_index",
            False,
            "Submission index mismatch",
        ),
        (
            "Unknown experiment group",
            "group",
            "unknown",
            "Unexpected experiment group",
        ),
        (
            "Unknown measurement setting",
            "setting",
            "ZZ",
            "Unexpected experiment setting",
        ),
        (
            "Duplicate group-setting combination",
            "setting",
            "XXX",
            "Duplicate group-setting combination",
        ),
    )

    for label, key, value, message in mutations:

        modified = copy.deepcopy(ideal_records)
        modified[0][key] = value

        expect_batch_rejection(
            label,
            lambda: process_experiment_results(
                ideal_result, modified
            ),
            message,
        )

    modified = copy.deepcopy(ideal_records)
    modified[0] = None

    expect_batch_rejection(
        "Invalid submission record type",
        lambda: process_experiment_results(
            ideal_result, modified
        ),
        "Invalid submission record",
    )

    invalid_pubs = list(ideal_result)
    invalid_pubs[44] = make_pub(["000"] * 999)

    expect_batch_rejection(
        "Invalid final circuit shot count",
        lambda: process_experiment_results(
            PrimitiveResult(invalid_pubs),
            ideal_records,
        ),
        "Unexpected BitArray shot count",
    )

    invalid_pubs = list(ideal_result)

    invalid_pubs[22] = make_pub(
        ["000"] * SHOTS,
        register="meas",
    )

    expect_batch_rejection(
        "Invalid middle circuit register",
        lambda: process_experiment_results(
            PrimitiveResult(invalid_pubs),
            ideal_records,
        ),
        "Unexpected classical register inventory",
    )

    require(
        len(batch_rejections) == 14,
        "Batch rejection inventory mismatch",
    )

    require(
        len(batch_positive) == 3,
        "Batch positive inventory mismatch",
    )

finally:

    for path, original in protected.items():

        require(
            path.read_bytes() == original,
            f"Protected dependency changed: {path.name}",
        )

    for name, original in original_core_functions.items():

        require(
            getattr(core, name) is original,
            f"Scientific core function changed: {name}",
        )

print("\n=== STEP 143A.3G.3C FINAL SUMMARY ===")
print("Full experiment result processing: PASS")
print("Circuit results per experiment: 45/45")
print("Raw measurements per experiment: 45000/45000")
print("Experiment groups: 9/9")
print("Measurement settings per group: 5/5")
print("Ideal fidelity controls: 9/9 PASS")
print("Differentiated fidelity controls: 9/9 PASS")
print("Random control aggregation: PASS")
print("Statistical comparisons: 4/4 PASS")
print("Shuffled submission order: PASS")
print("Batch positive tests: 3/3 PASS")
print("Batch rejection tests: 14/14 PASS")
print("Combined measurement rejection tests: 33/33 PASS")
print("Combined measurement positive tests: 10/10 PASS")
print("Scientific core functions: 7/7 UNCHANGED")
print("Protected dependencies: 18/18 UNCHANGED")
print("Permanent files intentionally created: 0")
print("Hardware jobs submitted: 0")
print("\nFULL EXPERIMENT RESULTS PROTOTYPE: PASS")
