from pathlib import Path
from datetime import datetime, timezone
from collections import Counter
import hashlib
import json
import math
import numpy as np
import scipy
from scipy.stats import norm

root = Path.cwd()

def require(condition, message):
    if not condition:
        raise RuntimeError(message)

def digest(data):
    return hashlib.sha256(data).hexdigest()

def close(actual, expected, label):

    require(
        math.isclose(
            float(actual),
            float(expected),
            rel_tol=1e-9,
            abs_tol=0.0
        ),
        "Numerical mismatch: " + label
    )

require(
    root.resolve() == (Path.home() / "QNOID").resolve(),
    "Incorrect working directory"
)

print("=== EXPERIMENT 011 INDEPENDENT STATISTICAL REPRODUCTION ===")
print("NUMPY VERSION:", np.__version__)
print("SCIPY VERSION:", scipy.__version__)

stamp = "20261222T211521398187Z"

pins = {
    "experiment_011_preexecution_protocol.json":
        "b433cd1483b1f7b7078ec433030e6748f81fbb983e3bcb1c1f637294b254bfa7",
    "experiment_011_preexecution_protocol.sha256":
        "b5ab4e122f0ea91217e4e4595f98dcf02fe21d95dd8863bd71733d1b8b786545",
    f"experiment_011_plan_{stamp}.json":
        "44cb563974b93ca307e360847e5cd80c728409467f129461b1683baac0f18cef",
    f"experiment_011_plan_{stamp}.sha256":
        "e9a3e3438487fc2b1014aa2227cda2002c3db49f7ab7a55262402bd9b66a8c96",
    f"experiment_011_job_{stamp}.json":
        "9f699088bf462bdcb73c650efb4173c38c26e65f58b8fab3b9b7065245e21c7e",
    f"experiment_011_job_{stamp}.sha256":
        "23bad7c49f7ad8c56dd561f9d3a639754a405d91d5758387d1f082d557b3bdaf",
    f"experiment_011_results_{stamp}.json":
        "9187a8863b5063b14ee6f53c2c8b77b1894cace33dfdf71ef7fe050803a550ca",
    f"experiment_011_results_{stamp}.sha256":
        "ebf52c7d28b8e6383580f1dd32ae27ac06ede09ecb25b0fbc8245e425d30aec5",
    "smartselect_v030.py":
        "e3fda77488367e76bad36b9072bcb42284074c9e08c3780db1680293edca49cb",
    "qnoid_science_verify_v030.py":
        "56ec36315bfaf0ab7691c521c636d77e5d05fed899e27563377fc8196f894aa4",
    "qnoid_statistical_report_v010.json":
        "11d61a5ac7690b5fb836223d1fcba78f40f71088bd907acf92062c2348046904",
    "experiment_010_statistical_report_v010.json":
        "ae7f03c605d30eb5774f5c5e71792c2bc7f4a902522685ce00e416f8783bc831",
    "experiment_010_preexecution_protocol.json":
        "25aa9bd80a8e61a9ff0e68bdd1a5937bbc65fcba0be959603d55ee7e1e9cccaf"
}

protected = {}

print("\n=== TRUSTED INPUT FINGERPRINTS ===")

for name, expected in pins.items():

    path = root / name
    data = path.read_bytes()

    require(
        digest(data) == expected,
        "Fingerprint mismatch: " + name
    )

    protected[path] = data

    print("FINGERPRINT PASS:", name)

initial_inventory = {
    root / name for name in pins
    if name.startswith("experiment_011")
}

require(
    set(root.glob("experiment_011*")) == initial_inventory,
    "Unexpected Experiment 011 inventory"
)

protocol = json.loads(
    protected[root / "experiment_011_preexecution_protocol.json"]
)

previous_protocol = json.loads(
    protected[root / "experiment_010_preexecution_protocol.json"]
)

plan = json.loads(
    protected[root / f"experiment_011_plan_{stamp}.json"]
)

job = json.loads(
    protected[root / f"experiment_011_job_{stamp}.json"]
)

results = json.loads(
    protected[root / f"experiment_011_results_{stamp}.json"]
)

require(protocol["experiment"] == "011", "Experiment mismatch")
require(protocol["backend"] == "ibm_kingston", "Backend mismatch")
require(protocol["status"] == "pre_execution", "Protocol status mismatch")
require(protocol["seed"] == 5011, "Seed mismatch")

require(
    protocol["analysis"] == previous_protocol["analysis"],
    "Statistical methodology mismatch"
)

require(
    job["job_id"] == results["job_id"] == "dclegr1kg2os73ennv1g",
    "Job ID mismatch"
)

require(results["plan"] == plan, "Embedded plan mismatch")

print("PRE-SPECIFIED METHODOLOGY: PASS")

expected_scores = {
    "default": 1.924,
    "best": 1.958,
    "random_01": 0.088,
    "random_02": 1.908,
    "random_03": 1.156,
    "random_04": 1.848,
    "random_05": 1.862,
    "worst": 0.100
}

expected_variances = {
    "default": 0.00014922922922922937,
    "best": 8.315115115115122e-05,
    "random_01": 0.0019980540540540537,
    "random_02": 0.0001795555555555557,
    "random_03": 0.0013264304304304304,
    "random_04": 0.000292740740740741,
    "random_05": 0.000266726726726727,
    "worst": 0.0019969249249249246
}

expected_matches = {
    "default": [983, 979],
    "best": [987, 992],
    "random_01": [525, 519],
    "random_02": [984, 970],
    "random_03": [818, 760],
    "random_04": [962, 962],
    "random_05": [967, 964],
    "worst": [528, 522]
}

measurements = results["measurements"]

require(
    set(measurements) == set(expected_scores),
    "Measurement group inventory mismatch"
)

groups = {}
total_measurements = 0
total_circuits = 0

print("\n=== NUMPY RAW MEASUREMENT REPRODUCTION ===")

for group in expected_scores:

    require(
        set(measurements[group]) == {"X", "Z"},
        "Basis inventory mismatch"
    )

    bases = {}

    for index, basis in enumerate(["X", "Z"]):

        record = measurements[group][basis]
        bitstrings = record["bitstrings"]
        counts = record["counts"]
        n = record["shots"]

        require(n == 1000, "Shot count mismatch")
        require(len(bitstrings) == n, "Bitstring count mismatch")

        require(
            all(b in {"00", "01", "10", "11"} for b in bitstrings),
            "Invalid bitstring"
        )

        require(
            Counter(bitstrings) == Counter(counts),
            "Bitstring/count mismatch"
        )

        outcomes = np.array(
            [1 if b in {"00", "11"} else -1 for b in bitstrings],
            dtype=np.float64
        )

        matching = int(np.count_nonzero(outcomes == 1))

        require(
            matching == expected_matches[group][index],
            "Matching outcome count mismatch"
        )

        correlation = float(np.mean(outcomes))

        sampling_variance = float(
            np.var(outcomes, ddof=1) / n
        )

        bases[basis] = {
            "shots": n,
            "matching_outcomes": matching,
            "correlation": correlation,
            "sampling_variance": sampling_variance
        }

        total_measurements += n
        total_circuits += 1

        print("GROUP:", group, "BASIS:", basis)
        print("SHOTS:", n)
        print("MATCHING OUTCOMES:", matching)
        print("CORRELATION:", correlation)
        print("SAMPLING VARIANCE:", sampling_variance)
        print("RAW MEASUREMENT REPRODUCTION: PASS")

    score = float(np.sum([
        bases[b]["correlation"] for b in ["X", "Z"]
    ]))

    variance = float(np.sum([
        bases[b]["sampling_variance"] for b in ["X", "Z"]
    ]))

    close(score, expected_scores[group], group + " score")
    close(variance, expected_variances[group], group + " variance")

    groups[group] = {
        "score": score,
        "sampling_variance": variance,
        "bases": bases
    }

    print("GROUP SCORE:", score)
    print("GROUP VARIANCE:", variance)
    print("GROUP REPRODUCTION: PASS")
    print()

require(total_measurements == 16000, "Measurement total mismatch")
require(total_circuits == 16, "Circuit total mismatch")

random_names = [f"random_{i:02d}" for i in range(1, 6)]

random_scores = np.array(
    [groups[name]["score"] for name in random_names],
    dtype=np.float64
)

random_variances = np.array(
    [groups[name]["sampling_variance"] for name in random_names],
    dtype=np.float64
)

random_mean = float(np.mean(random_scores))
random_median = float(np.median(random_scores))

random_mean_variance = float(
    np.sum(random_variances) / len(random_names) ** 2
)

close(random_mean, 1.3724, "Random mean")
close(random_median, 1.848, "Random median")
close(
    random_mean_variance,
    0.0001625403003003003,
    "Random mean sampling variance"
)

print("\n=== RANDOM CONTROL REPRODUCTION ===")
print("RANDOM CONTROLS:", len(random_names))
print("RANDOM MEAN:", random_mean)
print("RANDOM MEDIAN:", random_median)
print("RANDOM MEAN SAMPLING VARIANCE:", random_mean_variance)

def compare(name, baseline, baseline_variance):

    difference = groups["best"]["score"] - baseline

    variance = (
        groups["best"]["sampling_variance"] +
        baseline_variance
    )

    require(variance > 0, "Non-positive comparison variance")

    se = float(np.sqrt(variance))
    z = float(difference / se)

    p_value = float(2 * norm.sf(abs(z)))

    lower, upper = norm.interval(
        0.95,
        loc=difference,
        scale=se
    )

    return {
        "comparison": name,
        "difference": difference,
        "relative_improvement_percent":
            100 * difference / baseline if baseline != 0 else None,
        "standard_error": se,
        "z_statistic": z,
        "p_value": p_value,
        "ci_95_lower": float(lower),
        "ci_95_upper": float(upper)
    }

comparisons = [
    compare(
        "best_minus_default",
        groups["default"]["score"],
        groups["default"]["sampling_variance"]
    ),
    compare(
        "best_minus_random_mean",
        random_mean,
        random_mean_variance
    )
]

p_values = np.array(
    [row["p_value"] for row in comparisons],
    dtype=np.float64
)

order = np.argsort(p_values)

adjusted_sorted = np.minimum(
    1.0,
    np.maximum.accumulate(
        p_values[order] *
        np.arange(len(p_values), 0, -1)
    )
)

for position, original_index in enumerate(order):

    row = comparisons[int(original_index)]

    row["holm_adjusted_p"] = float(adjusted_sorted[position])

    row["directional_support"] = bool(row["difference"] > 0)

    row["statistical_support"] = bool(
        row["directional_support"] and
        row["holm_adjusted_p"] < 0.05
    )

expected_comparisons = {
    "best_minus_default": {
        "difference": 0.03400000000000003,
        "relative_improvement_percent": 1.7671517671517687,
        "standard_error": 0.015244027695474073,
        "z_statistic": 2.2303816733483486,
        "p_value": 0.025722115188278084,
        "ci_95_lower": 0.004122254737539736,
        "ci_95_upper": 0.06387774526246032,
        "holm_adjusted_p": 0.025722115188278084
    },
    "best_minus_random_mean": {
        "difference": 0.5856000000000001,
        "relative_improvement_percent": 42.669775575633935,
        "standard_error": 0.015674547886668104,
        "z_statistic": 37.35992924542843,
        "p_value": 1.7492576619065514e-305,
        "ci_95_lower": 0.5548784506681822,
        "ci_95_upper": 0.616321549331818,
        "holm_adjusted_p": 3.498515323813103e-305
    }
}

cross_checks = 0

print("\n=== INDEPENDENT NUMERICAL CROSS-CHECKS ===")

for row in comparisons:

    name = row["comparison"]

    for field, expected in expected_comparisons[name].items():

        close(row[field], expected, name + " " + field)

        cross_checks += 1

        print("NUMERICAL MATCH:", name, field)

    require(row["directional_support"], "Directional support mismatch")
    require(row["statistical_support"], "Statistical support mismatch")

    print("DECISION RULE MATCH:", name)
    print(json.dumps(row, indent=2, allow_nan=False))

require(cross_checks == 16, "Numerical cross-check total mismatch")

report = {
    "project": "QNOID",
    "report_version": "1.0.0",
    "experiment": "011",
    "backend": "ibm_kingston",
    "job_id": job["job_id"],
    "created_utc": datetime.now(timezone.utc).isoformat(),
    "analysis_type": "pre_specified",
    "numpy_version": np.__version__,
    "scipy_version": scipy.__version__,
    "input_sha256": pins,
    "methodology": protocol["analysis"],
    "groups": groups,
    "random_controls": {
        "count": len(random_names),
        "mean": random_mean,
        "median": random_median,
        "mean_sampling_variance": random_mean_variance
    },
    "comparisons": comparisons,
    "exploratory": {
        "best_minus_random_median":
            groups["best"]["score"] - random_median,
        "best_minus_worst":
            groups["best"]["score"] - groups["worst"]["score"],
        "best_minus_strongest_random":
            groups["best"]["score"] - float(np.max(random_scores)),
        "random_controls_outperformed":
            int(np.count_nonzero(
                groups["best"]["score"] > random_scores
            ))
    },
    "summary": {
        "measurements": total_measurements,
        "circuits": total_circuits,
        "groups_verified": len(groups),
        "numerical_cross_checks": cross_checks,
        "planned_comparisons": len(comparisons),
        "statistically_supported_comparisons":
            sum(row["statistical_support"] for row in comparisons)
    },
    "limitations": protocol["limitations"] + [
        "Confidence intervals are unadjusted.",
        "Holm correction covers only the two planned tests.",
        "Random mean uncertainty is conditional on sampled pairs.",
        "Shared qubits and hardware drift may introduce dependence.",
        "Independent computational reproduction is not independent hardware replication.",
        "Extremely small approximate p-values are model-dependent and should not be interpreted as exact physical probabilities."
    ]
}

path = root / "experiment_011_statistical_report_v010.json"
sidecar = path.with_suffix(".sha256")

require(not path.exists(), "Statistical report already exists")
require(not sidecar.exists(), "Statistical report sidecar already exists")

data = (
    json.dumps(
        report,
        indent=2,
        sort_keys=True,
        ensure_ascii=True,
        allow_nan=False
    ) + "\n"
).encode("utf-8")

fingerprint = digest(data)

sidecar_data = (
    fingerprint + "  " + path.name + "\n"
).encode("utf-8")

created = []

try:

    with path.open("xb") as handle:
        created.append(path)
        handle.write(data)

    with sidecar.open("xb") as handle:
        created.append(sidecar)
        handle.write(sidecar_data)

    require(path.read_bytes() == data, "Report byte mismatch")

    require(
        json.loads(path.read_bytes()) == report,
        "Report JSON roundtrip mismatch"
    )

    require(
        sidecar.read_bytes() == sidecar_data,
        "Sidecar byte mismatch"
    )

    require(
        sidecar.read_text().split() ==
        [digest(path.read_bytes()), path.name],
        "Report fingerprint mismatch"
    )

    print("\n=== FINAL PROTECTED INPUT CHECKS ===")

    for protected_path, original_data in protected.items():

        require(
            protected_path.read_bytes() == original_data,
            "Protected input changed: " + protected_path.name
        )

        print("UNCHANGED PASS:", protected_path.name)

    require(
        set(root.glob("experiment_011*")) ==
        initial_inventory.union({path, sidecar}),
        "Final Experiment 011 inventory mismatch"
    )

except Exception:

    for created_path in reversed(created):
        if created_path.exists():
            created_path.unlink()

    raise

print("\n=== STEP 142D.2 FINAL SUMMARY ===")
print("TRUSTED INPUT FINGERPRINTS: 13/13")
print("RAW MEASUREMENTS REPRODUCED:", total_measurements)
print("MEASUREMENT CIRCUITS REPRODUCED: 16/16")
print("GROUP SCORES REPRODUCED: 8/8")
print("GROUP VARIANCES REPRODUCED: 8/8")
print("NUMERICAL CROSS-CHECKS: 16/16")
print("STATISTICAL DECISIONS REPRODUCED: 2/2")
print("STATISTICAL REPORT:", path.name)
print("REPORT BYTES:", len(data))
print("REPORT SHA256:", fingerprint)
print("SIDECAR SHA256:", digest(sidecar_data))
print("REPORT CREATED UTC:", report["created_utc"])
print("REPORT JSON ROUNDTRIP: PASS")
print("REPORT FINGERPRINT: PASS")
print("PROTECTED INPUTS UNCHANGED: 13/13")
print("HISTORICAL STATISTICAL REPORT UNCHANGED: True")
print("EXPERIMENT 010 STATISTICAL REPORT UNCHANGED: True")
print("TOTAL EXPERIMENT 011 FILES: 10")
print("NEW FILES CREATED: 2")
print("EXISTING FILES OVERWRITTEN: 0")
print("NEW HARDWARE JOBS SUBMITTED: 0")
print("INDEPENDENT STATISTICAL REPRODUCTION: PASS")