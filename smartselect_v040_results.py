# QNOID SmartSelect v0.4.0 results processor

# Experiment 012: three-qubit GHZ measurements.

# Result association is positional, not authenticated.

from qiskit.primitives.containers import (
    BitArray,
    DataBin,
    PrimitiveResult,
    SamplerPubResult,
)

import smartselect_v040_core as core

from smartselect_v040_core import require

SETTINGS = ("ZZZ", "XXX", "XYY", "YXY", "YYX")

SHOTS = 1000

GROUPS = (
    "default",
    "native",
    "best",
    "worst",
    "random01",
    "random02",
    "random03",
    "random04",
    "random05",
)

CIRCUIT_COUNT = 45

TOTAL_SHOTS = 45000

def extract_pub_measurement(pub, setting, shots):

    require(
        type(setting) is str and setting in SETTINGS,
        "Invalid measurement setting",
    )

    require(
        type(shots) is int and shots == SHOTS,
        "Unexpected experiment shot count",
    )

    require(
        type(pub) is SamplerPubResult,
        "Unexpected PUB result type",
    )

    data = pub.data

    require(
        type(data) is DataBin,
        "Unexpected measurement data type",
    )

    require(
        set(data.keys()) == {"c"},
        "Unexpected classical register inventory",
    )

    require(
        data.shape == (),
        "Unexpected measurement data shape",
    )

    bits = data.c

    require(
        type(bits) is BitArray,
        "Unexpected classical register type",
    )

    require(
        bits.shape == (),
        "Unexpected BitArray shape",
    )

    require(
        bits.num_bits == 3,
        "Unexpected measurement bit width",
    )

    require(
        bits.num_shots == shots,
        "Unexpected BitArray shot count",
    )

    counts = bits.get_counts()
    bitstrings = bits.get_bitstrings()

    return core.extract_measurement(
        setting,
        counts,
        bitstrings,
        shots,
    )

def process_experiment_results(result, records):

    require(
        type(result) is PrimitiveResult,
        "Unexpected experiment result type",
    )

    require(
        type(records) is list
        and len(records) == CIRCUIT_COUNT,
        "Unexpected submission record count",
    )

    require(
        len(result) == CIRCUIT_COUNT,
        "Unexpected experiment result count",
    )

    expected_pairs = {
        (group, setting)
        for group in GROUPS
        for setting in SETTINGS
    }

    observed_pairs = set()

    for index, record in enumerate(records):

        require(
            type(record) is dict,
            "Invalid submission record",
        )

        require(
            type(record.get("submission_index")) is int
            and record["submission_index"] == index,
            "Submission index mismatch",
        )

        group = record.get("group")
        setting = record.get("setting")

        require(
            type(group) is str and group in GROUPS,
            "Unexpected experiment group",
        )

        require(
            type(setting) is str and setting in SETTINGS,
            "Unexpected experiment setting",
        )

        pair = (group, setting)

        require(
            pair not in observed_pairs,
            "Duplicate group-setting combination",
        )

        observed_pairs.add(pair)

    require(
        observed_pairs == expected_pairs,
        "Incomplete experiment measurement inventory",
    )

    measurements = []
    grouped = {group: {} for group in GROUPS}

    for index, record in enumerate(records):

        group = record["group"]
        setting = record["setting"]

        measurement = extract_pub_measurement(
            result[index],
            setting,
            SHOTS,
        )

        measurement["submission_index"] = index
        measurement["group"] = group

        measurements.append(measurement)

        grouped[group][setting] = (
            measurement["successes"],
            measurement["shots"],
        )

    total_shots = sum(
        measurement["shots"]
        for measurement in measurements
    )

    require(
        total_shots == TOTAL_SHOTS,
        "Total experiment shot count mismatch",
    )

    require(
        sum(
            len(measurement["bitstrings"])
            for measurement in measurements
        ) == TOTAL_SHOTS,
        "Total raw measurement count mismatch",
    )

    analysis = {
        group: core.analyse(grouped[group])
        for group in GROUPS
    }

    random_controls = [
        analysis[group]
        for group in GROUPS
        if group.startswith("random")
    ]

    random_average = core.random_mean(
        random_controls
    )

    comparisons = {
        "best_vs_default": core.compare(
            analysis["best"],
            analysis["default"],
        ),
        "best_vs_native": core.compare(
            analysis["best"],
            analysis["native"],
        ),
        "best_vs_worst": core.compare(
            analysis["best"],
            analysis["worst"],
        ),
        "best_vs_random_mean": core.compare(
            analysis["best"],
            random_average,
        ),
    }

    return {
        "circuit_count": len(measurements),
        "total_shots": total_shots,
        "measurements": measurements,
        "groups": analysis,
        "random_mean": random_average,
        "comparisons": comparisons,
    }
