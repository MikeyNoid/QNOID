from pathlib import Path
from math import fsum, sqrt, erfc, isclose, isfinite
from collections import Counter
import hashlib
import json

root = Path.cwd()
path = root / "qnoid_statistical_report_v010.json"

expected_hash = (
    "11d61a5ac7690b5fb836223d1fcba78f40f71088bd907acf92062c2348046904"
)

def require(condition, message):
    if not condition:
        raise ValueError(message)

def digest(data):
    return hashlib.sha256(data).hexdigest()

original = path.read_bytes()

require(
    digest(original) == expected_hash,
    "Original report fingerprint mismatch"
)

report = json.loads(original)

print("ORIGINAL REPORT FINGERPRINT: PASS")

protected = {}
calculated_groups = {}
relative_improvements = []
default_rows = []
random_rows = []

def independent_group(group):
    scores = []
    variances = []

    for basis in ("X", "Z"):
        measurement = group[basis]
        bits = measurement["bitstrings"]
        n = len(bits)

        require(n == 1000, "Unexpected shot count")

        require(
            all(bit in ("00", "01", "10", "11") for bit in bits),
            "Invalid measurement bitstring"
        )

        require(
            dict(Counter(bits)) == measurement["counts"],
            "Raw measurement counts mismatch"
        )

        outcomes = [
            1 if bit in ("00", "11") else -1
            for bit in bits
        ]

        average = fsum(outcomes) / n

        variance = fsum(
            (value - average)**2
            for value in outcomes
        ) / (n - 1)

        scores.append(average)
        variances.append(variance / n)

    return fsum(scores), fsum(variances)

def independent_comparison(exp, label, best, control):
    difference = best[0] - control[0]
    se = sqrt(best[1] + control[1])

    require(se > 0, "Zero standard error")

    p = erfc(abs(difference / se) / sqrt(2))

    return {
        "experiment": exp,
        "comparison": label,
        "difference": difference,
        "p": p
    }

print("\n=== INDEPENDENT EXPERIMENT CALCULATIONS ===")

for number in range(5, 10):
    exp = f"{number:03d}"

    files = list(
        root.glob(f"experiment_{exp}_*results*.json")
    )

    require(
        len(files) == 1,
        "Missing or ambiguous results: " + exp
    )

    source = files[0]
    raw = source.read_bytes()

    evidence = next(
        entry for entry in report["evidence"]
        if entry["experiment"] == exp
    )

    require(
        digest(raw) == evidence["sha256"].get(source.name),
        "Evidence fingerprint mismatch: " + exp
    )

    protected[source] = digest(raw)

    data = json.loads(raw)

    recorded = next(
        entry for entry in report["experiments"]
        if entry["experiment"] == exp
    )

    groups = {
        name: independent_group(group)
        for name, group in data["measurements"].items()
    }

    calculated_groups[exp] = groups

    best = groups["best"]
    default = groups["default"]

    require(default[0] != 0, "Zero default score")

    relative = (
        (best[0] - default[0]) / default[0]
    ) * 100

    recorded_relative = recorded[
        "relative_default_improvement_percent"
    ]

    require(
        type(recorded_relative) in (int, float)
        and isfinite(recorded_relative)
        and isclose(
            relative,
            recorded_relative,
            rel_tol=1e-9,
            abs_tol=1e-10
        ),
        "Relative improvement mismatch: " + exp
    )

    relative_improvements.append(relative)

    default_rows.append(
        independent_comparison(
            exp, "default", best, default
        )
    )

    random_names = (
        [f"random_{i:02d}" for i in range(1, 6)]
        if exp == "009"
        else ["random"]
    )

    for name in random_names:
        random_rows.append(
            independent_comparison(
                exp, name, best, groups[name]
            )
        )

    if exp == "009":
        controls = [groups[name] for name in random_names]
        k = len(controls)

        random_mean = (
            fsum(value[0] for value in controls) / k,
            fsum(value[1] for value in controls) / k**2
        )

        random_rows.append(
            independent_comparison(
                exp, "random_mean", best, random_mean
            )
        )

    print(
        "EXP", exp,
        "| Relative improvement:", f"{relative:.8f}%",
        "| MATCH: True"
    )

def independent_holm(rows):
    ordered = sorted(rows, key=lambda row: row["p"])
    m = len(ordered)

    for rank, row in enumerate(ordered):
        row["holm_p"] = min(
            1.0,
            max(
                (m - j) * ordered[j]["p"]
                for j in range(rank + 1)
            )
        )

    return sum(
        row["holm_p"] < 0.05
        and row["difference"] > 0
        for row in ordered
    )

significant_default = independent_holm(default_rows)
significant_random = independent_holm(random_rows)

expected_summary = {
    "verified_experiments": len(calculated_groups),
    "default_comparisons": len(default_rows),
    "random_comparisons": len(random_rows),
    "significant_positive_default": significant_default,
    "significant_positive_random": significant_random,
    "mean_relative_default_improvement_percent":
        fsum(relative_improvements) / len(relative_improvements)
}

actual_summary = report["summary"]

require(
    set(actual_summary) == set(expected_summary),
    "Summary field mismatch"
)

print("\n=== INDEPENDENT AGGREGATE SUMMARY ===")

verified = 0

for field, expected in expected_summary.items():
    actual = actual_summary[field]

    if type(expected) is int:
        success = (
            type(actual) is int
            and actual == expected
        )
    else:
        success = (
            type(actual) in (int, float)
            and isfinite(actual)
            and isclose(
                actual,
                expected,
                rel_tol=1e-9,
                abs_tol=1e-10
            )
        )

    print("\nFIELD:", field)
    print("INDEPENDENT:", expected)
    print("RECORDED:", actual)
    print("MATCH:", success)

    require(success, "Summary mismatch: " + field)
    verified += 1

unchanged = sum(
    digest(source.read_bytes()) == fingerprint
    for source, fingerprint in protected.items()
)

require(
    unchanged == 5,
    "Protected evidence changed"
)

require(
    path.read_bytes() == original,
    "Original report changed"
)

require(
    sum(len(groups) for groups in calculated_groups.values()) == 24,
    "Unexpected group count"
)

print("\n=== STEP 140D.1 FINAL SUMMARY ===")
print("EXPERIMENTS INDEPENDENTLY RECALCULATED: 5/5")
print("RELATIVE IMPROVEMENTS VERIFIED: 5/5")
print("GROUPS RECALCULATED: 24/24")
print("COMPARISONS RECALCULATED: 15/15")
print("AGGREGATE SUMMARY FIELDS VERIFIED:", f"{verified}/6")
print("PROTECTED RESULTS UNCHANGED:", f"{unchanged}/5")
print("ORIGINAL REPORT UNCHANGED: True")
print("FILES MODIFIED: 0")
print("IBM HARDWARE JOBS SUBMITTED: 0")
print("AGGREGATE VALIDATION: PASS")