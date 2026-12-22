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

def digest(data):
    return hashlib.sha256(data).hexdigest()

def check(condition, label):
    require(condition, label)
    print("PASS:", label)

require(
    root.resolve() == (Path.home() / "QNOID").resolve(),
    "Incorrect working directory"
)

print("=== EXPERIMENT 010 FORMAL PROTOCOL COMPLIANCE ===")

expected = {
    "experiment_010_preexecution_protocol.json":
        "25aa9bd80a8e61a9ff0e68bdd1a5937bbc65fcba0be959603d55ee7e1e9cccaf",
    "experiment_010_plan_20261222T202525502247Z.json":
        "e03642229e4b77166ac9966e443c6ba24953fbf46828d74a53db99d2c49e3de8",
    "experiment_010_job_20261222T202525502247Z.json":
        "cc3a27561eb4a7799f896283f326923dc93c6153cccccf56f8cfc2f984783323",
    "experiment_010_results_20261222T202525502247Z.json":
        "5bf6c69efc10c8a03e77a88bf25fe2f3098420f186b6d845b0f4fd1edf935032",
    "experiment_010_statistical_report_v010.json":
        "ae7f03c605d30eb5774f5c5e71792c2bc7f4a902522685ce00e416f8783bc831",
    "qnoid_statistical_report_v010.json":
        "11d61a5ac7690b5fb836223d1fcba78f40f71088bd907acf92062c2348046904",
    "smartselect_v030.py":
        "e3fda77488367e76bad36b9072bcb42284074c9e08c3780db1680293edca49cb",
    "qnoid_science_verify_v030.py":
        "56ec36315bfaf0ab7691c521c636d77e5d05fed899e27563377fc8196f894aa4"
}

snapshot = {}
loaded = {}

print("\n=== PROTECTED INPUT VERIFICATION ===")

for name, fingerprint in expected.items():
    data = (root / name).read_bytes()
    check(digest(data) == fingerprint, name)
    snapshot[name] = data

    if name.endswith(".json"):
        loaded[name] = json.loads(data)

protocol = loaded[
    "experiment_010_preexecution_protocol.json"
]

plan_name = "experiment_010_plan_20261222T202525502247Z.json"
plan = loaded[plan_name]

job = loaded[
    "experiment_010_job_20261222T202525502247Z.json"
]

results = loaded[
    "experiment_010_results_20261222T202525502247Z.json"
]

report = loaded[
    "experiment_010_statistical_report_v010.json"
]

print("\n=== EXPERIMENTAL PARAMETER COMPLIANCE ===")

check(protocol["status"] == "pre_execution",
      "Protocol status")

check(protocol["experiment"] == plan["experiment"]
      == report["experiment"] == "010",
      "Experiment identifier")

check(protocol["backend"] == plan["backend"]
      == report["backend"] == "ibm_fez",
      "Quantum backend")

check(protocol["seed"] == plan["seed"] == 5010,
      "Random seed")

check(protocol["random_pairs"]
      == plan["random_pair_count"] == 5,
      "Random control count")

check(protocol["shots_per_circuit"]
      == plan["shots_per_circuit"] == 1000,
      "Shots per circuit")

check(protocol["software"] == "smartselect_v030.py",
      "Declared execution software")

check(protocol["software_sha256"]
      == digest(snapshot["smartselect_v030.py"]),
      "Declared software fingerprint")

check(plan["version"] == "0.3.0",
      "Execution software version")

check(results["plan"] == plan,
      "Embedded results plan matches original plan")

check(job["plan"] == plan_name,
      "Job-to-plan linkage")

check(job["job_id"] == results["job_id"]
      == report["job_id"],
      "Consistent hardware job identifier")

print("\n=== CALIBRATION PREVIEW COMPLIANCE ===")

preview = protocol["calibration_preview"]["groups"]

check(set(preview) == set(plan["groups"]),
      "Exact experimental group membership")

for name, group in preview.items():

    actual = plan["groups"][name]

    check(group["pair"] == actual["pair"],
          name + " physical qubit pair")

    check(group["score"] == actual["score"],
          name + " calibration ranking score")

print("CALIBRATION PREVIEW GROUPS MATCHED: 8/8")
print("OBSERVED GROUP CALIBRATION DIFFERENCES: 0")

print("\n=== CIRCUIT AND MEASUREMENT COMPLIANCE ===")

bases = set(protocol["measurement_bases"])

check(bases == {"X", "Z"},
      "Declared measurement bases")

expected_circuits = {
    (name, basis)
    for name in preview
    for basis in bases
}

order = plan["submission_order"]

actual_circuits = [
    (item["group"], item["basis"])
    for item in order
]

check(len(order) == protocol["planned_circuits"] == 16,
      "Planned circuit count")

check(Counter(actual_circuits)
      == Counter(expected_circuits),
      "Exact circuit coverage without duplicates")

for item in order:

    check(
        item["layout"] == preview[item["group"]]["pair"],
        item["group"] + " " + item["basis"] + " layout"
    )

measurements = results["measurements"]

check(set(measurements) == set(preview),
      "Complete measurement group coverage")

total = 0

for name in sorted(preview):

    check(set(measurements[name]) == bases,
          name + " measurement basis coverage")

    for basis in sorted(bases):

        entry = measurements[name][basis]
        bits = entry["bitstrings"]

        check(
            entry["shots"] == len(bits)
            == protocol["shots_per_circuit"],
            name + " " + basis + " shot count"
        )

        check(
            all(bit in {"00", "01", "10", "11"}
                for bit in bits),
            name + " " + basis + " bitstring validity"
        )

        check(
            Counter(bits) == Counter(entry["counts"]),
            name + " " + basis + " raw measurement consistency"
        )

        total += len(bits)

check(total == protocol["planned_measurements"] == 16000,
      "Total measurement count")

print("\n=== STATISTICAL PROTOCOL COMPLIANCE ===")

check(report["analysis_type"] == "pre_specified",
      "Declared analysis type")

check(report["methodology"] == protocol["analysis"],
      "Exact statistical methodology")

check(report["methodology"]["significance_threshold"] == 0.05,
      "Pre-specified significance threshold")

check(report["methodology"]["confidence_level"] == 0.95,
      "Pre-specified confidence level")

check(report["methodology"]["primary_and_secondary_adjustment"]
      == "Holm across two tests",
      "Pre-specified multiple-testing correction")

comparisons = report["comparisons"]

check(
    Counter(row["comparison"] for row in comparisons)
    == Counter(["best_minus_default", "best_minus_random_mean"]),
    "Exact planned statistical comparisons"
)

for row in comparisons:

    supported = (
        row["difference"] > 0
        and row["holm_adjusted_p"] < 0.05
    )

    check(
        row["statistical_support"] == supported,
        row["comparison"] + " decision rule"
    )

    check(
        row["directional_support"] == (row["difference"] > 0),
        row["comparison"] + " directional rule"
    )

check(
    report["methodology"]["exploratory_comparisons"]
    == "Descriptive only",
    "Exploratory comparison policy"
)

for limitation in protocol["limitations"]:
    check(limitation in report["limitations"],
          "Preserved limitation: " + limitation)

print("\n=== RECORDED LOCAL CHRONOLOGY ===")

protocol_time = datetime.fromisoformat(
    protocol["created_utc"]
)

calibration_time = datetime.fromisoformat(
    plan["calibration_retrieved_utc"]
)

results_time = datetime.fromisoformat(
    results["recorded_utc"]
)

report_time = datetime.fromisoformat(
    report["created_utc"]
)

print("PROTOCOL:", protocol_time.isoformat())
print("CALIBRATION:", calibration_time.isoformat())
print("RESULTS:", results_time.isoformat())
print("REPORT:", report_time.isoformat())

check(
    protocol_time < calibration_time
    < results_time < report_time,
    "Recorded local chronology"
)

print("\n=== POST-VERIFICATION FILE INTEGRITY ===")

for name, data in snapshot.items():

    check(
        (root / name).read_bytes() == data,
        name + " unchanged"
    )

print("\n=== STEP 141E.5B FINAL SUMMARY ===")
print("PROTECTED INPUT FINGERPRINTS: 8/8")
print("EXPERIMENTAL PARAMETER COMPLIANCE: PASS")
print("CALIBRATION PREVIEW GROUPS MATCHED: 8/8")
print("OBSERVED GROUP CALIBRATION DIFFERENCES: 0")
print("CIRCUIT COVERAGE: 16/16")
print("MEASUREMENT COVERAGE: 16000/16000")
print("PLANNED STATISTICAL COMPARISONS: 2/2")
print("STATISTICAL METHODOLOGY COMPLIANCE: PASS")
print("RECORDED LOCAL CHRONOLOGY: PASS")
print("HISTORICAL STATISTICAL REPORT UNCHANGED: True")
print("PROTECTED FILES UNCHANGED: 8/8")
print("NEW FILES CREATED: 0")
print("EXISTING FILES MODIFIED: 0")
print("NEW HARDWARE JOBS SUBMITTED: 0")
print("LOCAL PROTOCOL COMPLIANCE: PASS")