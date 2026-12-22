from pathlib import Path
from collections import Counter
from datetime import datetime
import hashlib
import json
import math

root = Path.cwd()

def require(condition, message):
    if not condition:
        raise RuntimeError(message)

def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def check(condition, label):
    require(condition, label)
    print("PASS:", label)

require(
    root.resolve() == (Path.home() / "QNOID").resolve(),
    "Incorrect working directory"
)

print("=== EXPERIMENT 011 FULL PROTOCOL COMPLIANCE ===")

stamp = "20261222T211521398187Z"

pins = {
    "experiment_011_preexecution_protocol.json":
        "b433cd1483b1f7b7078ec433030e6748f81fbb983e3bcb1c1f637294b254bfa7",
    f"experiment_011_plan_{stamp}.json":
        "44cb563974b93ca307e360847e5cd80c728409467f129461b1683baac0f18cef",
    f"experiment_011_job_{stamp}.json":
        "9f699088bf462bdcb73c650efb4173c38c26e65f58b8fab3b9b7065245e21c7e",
    f"experiment_011_results_{stamp}.json":
        "9187a8863b5063b14ee6f53c2c8b77b1894cace33dfdf71ef7fe050803a550ca",
    "experiment_011_statistical_report_v010.json":
        "8c8da0beeac3ee38e3ac27b33c1174c9b4ab907bdeb515c9a6563eeeb78fa2e4",
    "experiment_010_preexecution_protocol.json":
        "25aa9bd80a8e61a9ff0e68bdd1a5937bbc65fcba0be959603d55ee7e1e9cccaf",
    "experiment_010_statistical_report_v010.json":
        "ae7f03c605d30eb5774f5c5e71792c2bc7f4a902522685ce00e416f8783bc831",
    "qnoid_statistical_report_v010.json":
        "11d61a5ac7690b5fb836223d1fcba78f40f71088bd907acf92062c2348046904",
    "smartselect_v030.py":
        "e3fda77488367e76bad36b9072bcb42284074c9e08c3780db1680293edca49cb",
    "experiment_009_plan_20261221T212325500377Z.json":
        "92a8b9e51f5598a4bbb4b7663359da6467e54cb6ba042ca0d50bf2caa034eb12"
}

print("\n=== TRUSTED INPUT FINGERPRINTS ===")

protected = {}

for name, expected in pins.items():
    path = root / name
    check(digest(path) == expected, name)
    protected[path] = expected

def load(name):
    return json.loads((root / name).read_bytes())

protocol = load("experiment_011_preexecution_protocol.json")
plan = load(f"experiment_011_plan_{stamp}.json")
job = load(f"experiment_011_job_{stamp}.json")
results = load(f"experiment_011_results_{stamp}.json")
report = load("experiment_011_statistical_report_v010.json")
previous = load("experiment_010_preexecution_protocol.json")
historical = load("experiment_009_plan_20261221T212325500377Z.json")

print("\n=== EXECUTION PARAMETER COMPLIANCE ===")

check(protocol["status"] == "pre_execution", "Protocol status")
check(protocol["experiment"] == plan["experiment"] == report["experiment"] == "011", "Experiment identity")
check(protocol["backend"] == plan["backend"] == report["backend"] == "ibm_kingston", "Backend identity")
check(protocol["seed"] == plan["seed"] == 5011, "Random seed")
check(protocol["random_pairs"] == plan["random_pair_count"] == 5, "Random control count")
check(protocol["shots_per_circuit"] == plan["shots_per_circuit"] == 1000, "Shots per circuit")
check(protocol["measurement_bases"] == ["X", "Z"], "Measurement bases")
check(protocol["software"] == "smartselect_v030.py", "Software identity")
check(protocol["software_sha256"] == digest(root / protocol["software"]), "Software fingerprint")
check(plan["version"] == "0.3.0", "Software version")
check(protocol["primary_metric"] == "S = <XX> + <ZZ>", "Primary metric")
check(protocol["ideal_witness_score"] == 2, "Ideal witness")
check(protocol["separable_bound"] == 1, "Separable bound")

print("\n=== CROSS-FILE RELATIONSHIPS ===")

check(results["plan"] == plan, "Embedded plan")
check(job["plan"] == f"experiment_011_plan_{stamp}.json", "Job plan reference")
check(job["job_id"] == results["job_id"] == report["job_id"] == "dclegr1kg2os73ennv1g", "Job identity")

print("\n=== CALIBRATION PREVIEW COMPLIANCE ===")

names = {
    "best", "default", "worst",
    "random_01", "random_02", "random_03",
    "random_04", "random_05"
}

preview = protocol["calibration_preview"]["groups"]

check(set(preview) == set(plan["groups"]) == names, "All eight groups retained")

for name in sorted(names):
    expected = preview[name]
    actual = plan["groups"][name]

    check(expected["pair"] == actual["pair"], name + " physical pair")
    check(expected["score"] == actual["score"], name + " calibration score")

pairs = [tuple(sorted(g["pair"])) for g in plan["groups"].values()]

check(len(set(pairs)) == 8, "Eight distinct physical pairs")

print("CALIBRATION PREVIEW GROUPS MATCHED: 8/8")

print("\n=== HISTORICAL CALIBRATION COMPARISON ===")

history = protocol["historical_comparison"]

check(history["previous_best_pair"] == historical["groups"]["best"]["pair"], "Historical best pair")

for name in ["best", "default", "worst"]:
    old = historical["groups"][name]["score"]
    new = plan["groups"][name]["score"]

    check(history[f"previous_{name}_score"] == old, name + " historical score")
    check(old != new, name + " calibration changed")

    print("PREVIOUS SCORE:", old)
    print("CURRENT SCORE:", new)

check(history["calibration_values_changed"] is True, "Historical change declaration")

print("\n=== SUBMISSION ORDER COMPLIANCE ===")

actual_order = [
    [entry["group"], entry["basis"]]
    for entry in plan["submission_order"]
]

check(actual_order == protocol["calibration_preview"]["submission_order"], "Exact preview submission order")

expected_coverage = {
    (name, basis)
    for name in names
    for basis in ["X", "Z"]
}

check(len(actual_order) == protocol["planned_circuits"] == 16, "Planned circuit count")
check(set(map(tuple, actual_order)) == expected_coverage, "Complete unique circuit coverage")

for index, entry in enumerate(plan["submission_order"], 1):
    check(
        entry["layout"] == plan["groups"][entry["group"]]["pair"],
        f"Circuit {index}: {entry['group']} {entry['basis']} layout"
    )

print("\n=== RAW MEASUREMENT COMPLIANCE ===")

check(set(results["measurements"]) == names, "Measurement group coverage")

total = 0
scores = {}

for name in sorted(names):
    bases = results["measurements"][name]
    check(set(bases) == {"X", "Z"}, name + " basis coverage")

    score = 0.0

    for basis in ["X", "Z"]:
        measurement = bases[basis]
        bits = measurement["bitstrings"]
        counts = measurement["counts"]

        check(measurement["shots"] == len(bits) == 1000, name + " " + basis + " shot count")
        check(all(bit in {"00", "01", "10", "11"} for bit in bits), name + " " + basis + " valid bitstrings")
        check(Counter(bits) == counts, name + " " + basis + " count reconstruction")

        matching = counts.get("00", 0) + counts.get("11", 0)
        correlation = 2 * matching / len(bits) - 1

        check(
            math.isclose(correlation, measurement["correlation"], abs_tol=1e-12),
            name + " " + basis + " correlation"
        )

        score += correlation
        total += len(bits)

    scores[name] = score

    check(
        math.isclose(score, report["groups"][name]["score"], abs_tol=1e-12),
        name + " statistical report score"
    )

check(total == protocol["planned_measurements"] == 16000, "Total planned measurements")

print("\n=== STATISTICAL METHODOLOGY COMPLIANCE ===")

check(protocol["analysis"] == previous["analysis"] == report["methodology"], "Exact pre-specified methodology")
check(report["analysis_type"] == "pre_specified", "Analysis classification")

random_mean = sum(
    scores[name]
    for name in names
    if name.startswith("random_")
) / 5

check(
    math.isclose(random_mean, report["random_controls"]["mean"], abs_tol=1e-12),
    "All five random controls included in mean"
)

expected_differences = {
    "best_minus_default": scores["best"] - scores["default"],
    "best_minus_random_mean": scores["best"] - random_mean
}

comparisons = report["comparisons"]

check(len(comparisons) == 2, "Exactly two planned statistical tests")
check({c["comparison"] for c in comparisons} == set(expected_differences), "Planned comparison identities")

ranked = sorted(comparisons, key=lambda c: c["p_value"])
holm = {}
running = 0.0

for index, comparison in enumerate(ranked):
    p = comparison["p_value"]
    check(0 <= p <= 1, comparison["comparison"] + " valid p-value")

    running = max(running, min(1.0, (2 - index) * p))
    holm[comparison["comparison"]] = running

for comparison in comparisons:
    name = comparison["comparison"]
    difference = expected_differences[name]
    adjusted = holm[name]

    check(
        math.isclose(difference, comparison["difference"], abs_tol=1e-12),
        name + " absolute difference"
    )

    check(
        math.isclose(adjusted, comparison["holm_adjusted_p"], rel_tol=1e-12, abs_tol=0.0),
        name + " Holm adjustment"
    )

    check(
        comparison["directional_support"] == (difference > 0),
        name + " directional decision"
    )

    check(
        comparison["statistical_support"] == (
            difference > 0 and adjusted < protocol["analysis"]["significance_threshold"]
        ),
        name + " statistical decision"
    )

check(report["summary"]["measurements"] == total, "Report measurement total")
check(report["summary"]["circuits"] == 16, "Report circuit total")
check(report["summary"]["groups_verified"] == 8, "Report group total")
check(report["summary"]["planned_comparisons"] == 2, "Report comparison total")
check(
    report["summary"]["statistically_supported_comparisons"]
    == sum(c["statistical_support"] for c in comparisons),
    "Report statistical decision total"
)

print("\n=== LIMITATIONS AND EXECUTION POLICY ===")

check(
    all(item in protocol["limitations"] for item in previous["limitations"]),
    "All historical protocol limitations retained"
)

check(
    all(item in report["limitations"] for item in protocol["limitations"]),
    "All Experiment 011 protocol limitations retained in report"
)

check(
    all(item in protocol["execution_policy"] for item in previous["execution_policy"]),
    "Historical execution policies retained"
)

check(
    len(protocol["limitations"]) == 11,
    "Eleven protocol limitations"
)

check(
    len(protocol["execution_policy"]) == 9,
    "Nine execution policies"
)

print("\n=== LOCAL CHRONOLOGY ===")

timestamps = [
    datetime.fromisoformat(protocol["created_utc"]),
    datetime.fromisoformat(plan["calibration_retrieved_utc"]),
    datetime.fromisoformat(results["recorded_utc"]),
    datetime.fromisoformat(report["created_utc"])
]

check(
    all(t.tzinfo is not None for t in timestamps),
    "Timezone-aware timestamps"
)

check(
    all(a < b for a, b in zip(timestamps, timestamps[1:])),
    "Local chronological ordering"
)

for label, timestamp in zip(
    ["Protocol", "Calibration", "Results", "Report"],
    timestamps
):
    print(label + ":", timestamp.isoformat())

print("\n=== FINAL PROTECTED INPUT CHECKS ===")

for path, expected in protected.items():
    check(digest(path) == expected, path.name + " unchanged")

print("\n=== VERIFICATION LIMITATIONS ===")
print("Local chronology is not independent preregistration.")
print("Local fingerprints do not authenticate IBM provenance.")
print("Calibration preview is not a complete authenticated snapshot.")
print("Distinct physical pairs may share individual qubits.")
print("Random-control inference is conditional on sampled pairs.")
print("Local records cannot prove absence of undisclosed hardware jobs.")
print("Statistical reproduction is not independent hardware replication.")

print("\n=== STEP 142E.2 FINAL SUMMARY ===")
print("TRUSTED INPUT FINGERPRINTS: 10/10")
print("CALIBRATION PREVIEW GROUPS MATCHED: 8/8")
print("HISTORICAL CALIBRATION SCORE CHANGES: 3/3")
print("SUBMISSION ORDER MATCHED: 16/16")
print("PHYSICAL LAYOUTS MATCHED: 16/16")
print("RAW MEASUREMENTS VERIFIED:", total)
print("RANDOM CONTROLS RETAINED: 5/5")
print("PLANNED STATISTICAL COMPARISONS: 2/2")
print("STATISTICAL DECISION RULES: 2/2")
print("PROTOCOL LIMITATIONS RETAINED: 11/11")
print("EXECUTION POLICIES RETAINED: 9/9")
print("LOCAL CHRONOLOGY: PASS")
print("PROTECTED INPUTS UNCHANGED: 10/10")
print("NEW FILES CREATED: 0")
print("NEW HARDWARE JOBS SUBMITTED: 0")
print("LOCAL PROTOCOL COMPLIANCE: PASS")