from pathlib import Path
from collections import Counter
import hashlib
import json
import math

root = Path.cwd()
path = root / "qnoid_statistical_report_v010.json"

expected_hash = (
    "11d61a5ac7690b5fb836223d1fcba78f40f71088bd907acf92062c2348046904"
)

def require(condition, message):
    if not condition:
        raise ValueError(message)

def unique_object(pairs):
    result = {}

    for key, value in pairs:
        require(
            key not in result,
            "Duplicate JSON key: " + key
        )
        result[key] = value

    return result

def reject_constant(value):
    raise ValueError("Invalid JSON constant: " + value)

def strict_load(data):
    return json.loads(
        data,
        object_pairs_hook=unique_object,
        parse_constant=reject_constant
    )

def exact_keys(obj, expected, label):
    require(
        isinstance(obj, dict),
        label + ": Expected object"
    )

    require(
        set(obj) == set(expected),
        label + ": Unexpected or missing fields"
    )

def finite_number(value, label):
    require(
        type(value) in (int, float)
        and math.isfinite(value),
        label + ": Invalid numeric value"
    )

def exact_identities(actual, expected, label):
    counts = Counter(actual)

    duplicates = [
        key for key, count in counts.items()
        if count > 1
    ]

    require(
        not duplicates,
        label + ": Duplicate identities: " + str(duplicates)
    )

    require(
        set(actual) == set(expected),
        label + ": Missing or unexpected identities"
    )

def validate_structure(report):

    exact_keys(report, {
        "analysis_software_sha256",
        "default_comparisons",
        "evidence",
        "experiments",
        "exploratory_random_comparisons",
        "limitations",
        "methodology",
        "python_version",
        "scipy_version",
        "software",
        "summary",
        "verifier_sha256",
        "version"
    }, "Report")

    experiments = {
        f"{number:03d}"
        for number in range(5, 10)
    }

    expected_default = {
        (exp, "default")
        for exp in experiments
    }

    expected_random = {
        (f"{number:03d}", "random")
        for number in range(5, 9)
    }

    expected_random.update({
        ("009", f"random_{number:02d}")
        for number in range(1, 6)
    })

    expected_random.add(("009", "random_mean"))

    for field in (
        "experiments",
        "evidence",
        "default_comparisons",
        "exploratory_random_comparisons"
    ):
        require(
            isinstance(report[field], list),
            field + ": Expected list"
        )

    exact_identities(
        [e["experiment"] for e in report["experiments"]],
        experiments,
        "Experiments"
    )

    print("EXPERIMENT IDENTITIES: PASS 5/5")

    exact_identities(
        [e["experiment"] for e in report["evidence"]],
        experiments,
        "Evidence"
    )

    print("EVIDENCE IDENTITIES: PASS 5/5")

    group_count = 0

    for experiment in report["experiments"]:
        exact_keys(experiment, {
            "experiment",
            "backend",
            "job_id",
            "groups",
            "relative_default_improvement_percent"
        }, "Experiment")

        exp = experiment["experiment"]

        expected_backend = (
            "ibm_fez" if exp in ("005", "006")
            else "ibm_kingston"
        )

        require(
            experiment["backend"] == expected_backend,
            "Backend mismatch: " + exp
        )

        groups = {"best", "default", "worst"}

        if exp == "009":
            groups.update({
                f"random_{number:02d}"
                for number in range(1, 6)
            })
        else:
            groups.add("random")

        exact_keys(
            experiment["groups"],
            groups,
            "Groups " + exp
        )

        finite_number(
            experiment["relative_default_improvement_percent"],
            "Relative improvement " + exp
        )

        for name, group in experiment["groups"].items():
            exact_keys(
                group,
                {"score", "sampling_variance"},
                exp + " " + name
            )

            finite_number(group["score"], "Witness score")
            finite_number(
                group["sampling_variance"],
                "Sampling variance"
            )

            require(
                -2 <= group["score"] <= 2,
                "Witness score outside valid range"
            )

            require(
                group["sampling_variance"] >= 0,
                "Negative sampling variance"
            )

            group_count += 1

    require(group_count == 24, "Incorrect group count")

    print("BACKEND IDENTITIES: PASS 5/5")
    print("EXACT GROUP STRUCTURES: PASS 24/24")

    families = {
        "default_comparisons": expected_default,
        "exploratory_random_comparisons": expected_random
    }

    for family, expected in families.items():
        rows = report[family]

        for row in rows:
            exact_keys(row, {
                "experiment",
                "comparison",
                "difference",
                "se",
                "z",
                "p",
                "lower",
                "upper",
                "holm_p"
            }, family)

            for field in (
                "difference", "se", "z", "p",
                "lower", "upper", "holm_p"
            ):
                finite_number(row[field], field)

            require(row["se"] > 0, "Invalid standard error")
            require(0 <= row["p"] <= 1, "Invalid p-value")
            require(0 <= row["holm_p"] <= 1, "Invalid Holm p-value")

            require(
                row["holm_p"] >= row["p"],
                "Adjusted p-value below raw p-value"
            )

            require(
                row["lower"] <= row["difference"] <= row["upper"],
                "Invalid confidence interval"
            )

        actual = [
            (row["experiment"], row["comparison"])
            for row in rows
        ]

        exact_identities(actual, expected, family)

        print(
            family.upper() + ": PASS",
            f"{len(actual)}/{len(expected)}"
        )

    print("COMPARISON FIELD VALIDATION: PASS")
    print("NUMERIC TYPE AND RANGE VALIDATION: PASS")

original = path.read_bytes()

require(
    hashlib.sha256(original).hexdigest() == expected_hash,
    "Original report fingerprint mismatch"
)

print("ORIGINAL REPORT FINGERPRINT: PASS")

report = strict_load(original)

print("STRICT JSON PARSING: PASS")

validate_structure(report)

require(
    path.read_bytes() == original,
    "Original report changed"
)

print("\n=== STEP 140C.1 STRUCTURAL VALIDATION ===")
print("EXPERIMENTS VERIFIED: 5/5")
print("EVIDENCE IDENTITIES VERIFIED: 5/5")
print("GROUPS VERIFIED: 24/24")
print("DEFAULT COMPARISONS VERIFIED: 5/5")
print("RANDOM COMPARISONS VERIFIED: 10/10")
print("DUPLICATE IDENTITIES DETECTED: 0")
print("ORIGINAL REPORT UNCHANGED: True")
print("FILES MODIFIED: 0")
print("IBM HARDWARE JOBS SUBMITTED: 0")
print("STRUCTURAL VALIDATION: PASS")