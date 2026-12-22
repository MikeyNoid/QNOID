from pathlib import Path
from collections import Counter
from statistics import mean, median
from datetime import datetime, timezone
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

def close(actual, expected, name):
    require(
        math.isclose(
            actual, expected,
            rel_tol=1e-9,
            abs_tol=0.0
        ),
        "Numerical mismatch: " + name
    )

require(
    root.resolve() == (Path.home() / "QNOID").resolve(),
    "Incorrect working directory"
)

expected = {
    "experiment_010_preexecution_protocol.json":
        "25aa9bd80a8e61a9ff0e68bdd1a5937bbc65fcba0be959603d55ee7e1e9cccaf",
    "experiment_010_plan_20261222T202525502247Z.json":
        "e03642229e4b77166ac9966e443c6ba24953fbf46828d74a53db99d2c49e3de8",
    "experiment_010_job_20261222T202525502247Z.json":
        "cc3a27561eb4a7799f896283f326923dc93c6153cccccf56f8cfc2f984783323",
    "experiment_010_results_20261222T202525502247Z.json":
        "5bf6c69efc10c8a03e77a88bf25fe2f3098420f186b6d845b0f4fd1edf935032",
    "qnoid_statistical_report_v010.json":
        "11d61a5ac7690b5fb836223d1fcba78f40f71088bd907acf92062c2348046904",
    "smartselect_v030.py":
        "e3fda77488367e76bad36b9072bcb42284074c9e08c3780db1680293edca49cb",
    "qnoid_science_verify_v030.py":
        "56ec36315bfaf0ab7691c521c636d77e5d05fed899e27563377fc8196f894aa4"
}

protected = {}

print("=== EXPERIMENT 010 STATISTICAL CROSS-VALIDATION ===")
print("NUMPY VERSION:", np.__version__)
print("SCIPY VERSION:", scipy.__version__)

for name, fingerprint in expected.items():
    path = root / name
    data = path.read_bytes()

    require(
        digest(data) == fingerprint,
        "Input fingerprint mismatch: " + name
    )

    protected[path] = data
    print("INPUT PASS:", name)

protocol = json.loads(
    protected[root / "experiment_010_preexecution_protocol.json"]
)

results = json.loads(
    protected[
        root / "experiment_010_results_20261222T202525502247Z.json"
    ]
)

require(
    protocol["analysis"]["primary_and_secondary_adjustment"]
    == "Holm across two tests",
    "Unexpected correction policy"
)

require(
    protocol["analysis"]["significance_threshold"] == 0.05,
    "Unexpected significance threshold"
)

require(
    protocol["analysis"]["confidence_level"] == 0.95,
    "Unexpected confidence level"
)

groups = [
    "default", "best",
    "random_01", "random_02", "random_03",
    "random_04", "random_05", "worst"
]

reference_scores = {
    "default": 1.832,
    "best": 1.948,
    "random_01": 1.884,
    "random_02": 1.942,
    "random_03": 1.802,
    "random_04": 1.862,
    "random_05": 1.572,
    "worst": 0.900
}

require(
    set(results["measurements"]) == set(groups),
    "Unexpected measurement groups"
)

stats = {}
total = 0

print("\n=== NUMPY MEASUREMENT REPRODUCTION ===")

for group in groups:

    score = 0.0
    variance = 0.0
    bases = {}

    require(
        set(results["measurements"][group]) == {"X", "Z"},
        "Unexpected measurement bases"
    )

    for basis in ["X", "Z"]:

        record = results["measurements"][group][basis]
        bits = record["bitstrings"]

        require(len(bits) == 1000, "Incorrect shot count")

        require(
            all(b in {"00", "01", "10", "11"} for b in bits),
            "Invalid bitstring"
        )

        require(
            dict(Counter(bits)) == record["counts"],
            "Bitstring/count mismatch"
        )

        values = np.array([
            1.0 if b in {"00", "11"} else -1.0
            for b in bits
        ])

        correlation = float(np.mean(values))

        sampling_variance = float(
            np.var(values, ddof=1) / len(values)
        )

        score += correlation
        variance += sampling_variance
        total += len(values)

        bases[basis] = {
            "shots": len(values),
            "matching_outcomes": sum(
                b in {"00", "11"} for b in bits
            ),
            "correlation": correlation,
            "sampling_variance": sampling_variance
        }

    close(score, reference_scores[group], group)

    stats[group] = {
        "score": score,
        "sampling_variance": variance,
        "bases": bases
    }

    print(
        group,
        "| score:", f"{score:.12f}",
        "| variance:", f"{variance:.12f}",
        "| PASS"
    )

require(total == 16000, "Total measurement mismatch")

random_groups = [
    stats[f"random_{i:02d}"]
    for i in range(1, 6)
]

random_scores = [g["score"] for g in random_groups]

random_mean = mean(random_scores)

random_variance = sum(
    g["sampling_variance"] for g in random_groups
) / 25

def compare(name, reference_score, reference_variance):

    difference = stats["best"]["score"] - reference_score

    se = math.sqrt(
        stats["best"]["sampling_variance"]
        + reference_variance
    )

    require(se > 0 and math.isfinite(se), "Invalid SE")

    z = difference / se
    p = float(2 * norm.sf(abs(z)))

    lower, upper = norm.interval(
        0.95,
        loc=difference,
        scale=se
    )

    return {
        "comparison": name,
        "difference": difference,
        "relative_improvement_percent":
            100 * difference / reference_score,
        "standard_error": se,
        "z_statistic": z,
        "p_value": p,
        "ci_95_lower": float(lower),
        "ci_95_upper": float(upper)
    }

comparisons = [
    compare(
        "best_minus_default",
        stats["default"]["score"],
        stats["default"]["sampling_variance"]
    ),
    compare(
        "best_minus_random_mean",
        random_mean,
        random_variance
    )
]

p_values = np.array([
    c["p_value"] for c in comparisons
])

order = np.argsort(p_values)

adjusted = np.minimum(
    1.0,
    np.maximum.accumulate(
        p_values[order] * np.array([2, 1])
    )
)

for position, index in enumerate(order):

    comparison = comparisons[int(index)]

    comparison["holm_adjusted_p"] = float(adjusted[position])

    comparison["directional_support"] = (
        comparison["difference"] > 0
    )

    comparison["statistical_support"] = (
        comparison["difference"] > 0
        and comparison["holm_adjusted_p"] < 0.05
    )

reference = [
    {
        "difference": 0.1160000000000001,
        "relative_improvement_percent": 6.3318777292576485,
        "standard_error": 0.02060486739973254,
        "z_statistic": 5.62973775805545,
        "p_value": 1.8048382225882938e-08,
        "ci_95_lower": 0.07561520199030086,
        "ci_95_upper": 0.15638479800969934,
        "holm_adjusted_p": 1.8048382225882938e-08
    },
    {
        "difference": 0.13559999999999994,
        "relative_improvement_percent": 7.4817920988744175,
        "standard_error": 0.013111176260844907,
        "z_statistic": 10.342321489869258,
        "p_value": 4.534182447108613e-25,
        "ci_95_lower": 0.1099025667337874,
        "ci_95_upper": 0.1612974332662125,
        "holm_adjusted_p": 9.068364894217225e-25
    }
]

checks = 0

print("\n=== INDEPENDENT STATISTICAL CROSS-CHECK ===")

for comparison, expected_values in zip(
    comparisons, reference
):

    print("\nCOMPARISON:", comparison["comparison"])

    for key, value in expected_values.items():

        close(
            comparison[key],
            value,
            comparison["comparison"] + ": " + key
        )

        checks += 1
        print(key, "| PASS")

    require(
        comparison["directional_support"] is True,
        "Directional outcome mismatch"
    )

    require(
        comparison["statistical_support"] is True,
        "Statistical outcome mismatch"
    )

    print("DIRECTIONAL SUPPORT: PASS")
    print("STATISTICAL SUPPORT: PASS")

require(checks == 16, "Numerical check count mismatch")

report = {
    "project": "QNOID",
    "report_version": "1.0.0",
    "experiment": "010",
    "backend": "ibm_fez",
    "job_id": "dcldpe4s3rfc73bdje40",
    "created_utc": datetime.now(timezone.utc).isoformat(),
    "analysis_type": "pre_specified",
    "numpy_version": np.__version__,
    "scipy_version": scipy.__version__,
    "input_sha256": expected,
    "methodology": protocol["analysis"],
    "groups": stats,
    "random_controls": {
        "count": 5,
        "mean": random_mean,
        "median": median(random_scores),
        "mean_sampling_variance": random_variance
    },
    "comparisons": comparisons,
    "exploratory": {
        "best_minus_random_median":
            stats["best"]["score"] - median(random_scores),
        "best_minus_worst":
            stats["best"]["score"] - stats["worst"]["score"],
        "best_minus_strongest_random":
            stats["best"]["score"] - max(random_scores),
        "random_controls_outperformed":
            sum(stats["best"]["score"] > s for s in random_scores)
    },
    "summary": {
        "measurements": total,
        "circuits": 16,
        "groups_verified": 8,
        "numerical_cross_checks": checks,
        "planned_comparisons": 2,
        "statistically_supported_comparisons": sum(
            c["statistical_support"] for c in comparisons
        )
    },
    "limitations": protocol["limitations"] + [
        "Confidence intervals are unadjusted approximate normal intervals.",
        "Holm correction applies to the two planned comparisons only.",
        "The strongest individual random control comparison is descriptive.",
        "Cross-validation uses the same preserved experimental dataset.",
        "The report does not establish independent quantum provenance."
    ]
}

for path, data in protected.items():
    require(
        path.read_bytes() == data,
        "Protected input changed: " + path.name
    )

target = root / "experiment_010_statistical_report_v010.json"
sidecar = target.with_suffix(".sha256")

require(
    not target.exists() and not sidecar.exists(),
    "Statistical report destination already exists"
)

data = (
    json.dumps(
        report,
        indent=2,
        sort_keys=True,
        allow_nan=False
    ) + "\n"
).encode("utf-8")

fingerprint = digest(data)

with target.open("xb") as handle:
    handle.write(data)

with sidecar.open("xb") as handle:
    handle.write(
        (fingerprint + "  " + target.name + "\n").encode("utf-8")
    )

require(target.read_bytes() == data, "Report byte mismatch")

require(
    json.loads(target.read_bytes()) == report,
    "Report JSON roundtrip failed"
)

require(
    sidecar.read_text().split()[0] == digest(target.read_bytes()),
    "Report fingerprint mismatch"
)

for path, original in protected.items():
    require(
        path.read_bytes() == original,
        "Protected input changed: " + path.name
    )

print("\n=== PRESERVED STATISTICAL REPORT ===")
print(data.decode("utf-8"))

print("=== STEP 141D.2 FINAL SUMMARY ===")
print("TRUSTED INPUTS VERIFIED: 7/7")
print("MEASUREMENTS REPRODUCED:", total)
print("WITNESS SCORES REPRODUCED: 8/8")
print("INDEPENDENT NUMERICAL CROSS-CHECKS: 16/16")
print("STATISTICALLY SUPPORTED COMPARISONS: 2/2")
print("REPORT FILE:", target.name)
print("REPORT BYTES:", len(data))
print("REPORT SHA256:", fingerprint)
print("SIDECAR FILE:", sidecar.name)
print("SIDECAR SHA256:", digest(sidecar.read_bytes()))
print("REPORT JSON ROUNDTRIP: PASS")
print("REPORT FINGERPRINT: PASS")
print("PROTECTED INPUTS UNCHANGED: 7/7")
print("HISTORICAL STATISTICAL REPORT UNCHANGED: True")
print("NEW FILES CREATED: 2")
print("EXISTING FILES OVERWRITTEN: 0")
print("NEW HARDWARE JOBS SUBMITTED: 0")
print("STATISTICAL VALIDATION AND PRESERVATION: PASS")