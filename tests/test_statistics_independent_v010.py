from pathlib import Path
from math import sqrt, erfc, isclose, fsum
from statistics import NormalDist
from collections import Counter
import hashlib
import json

root = Path.cwd()
report_path = root / "qnoid_statistical_report_v010.json"

expected_hash = (
    "11d61a5ac7690b5fb836223d1fcba78f40f71088bd907acf92062c2348046904"
)

def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def require(condition, message):
    if not condition:
        raise RuntimeError(message)

require(
    digest(report_path) == expected_hash,
    "Statistical report fingerprint mismatch"
)

report = json.loads(report_path.read_text(encoding="utf-8"))

print("REPORT FINGERPRINT: PASS")

fingerprints_checked = 0

for evidence in report["evidence"]:
    for filename, expected in evidence["sha256"].items():
        require(
            digest(root / filename) == expected,
            f"Evidence fingerprint mismatch: {filename}"
        )
        fingerprints_checked += 1

print("EVIDENCE FINGERPRINTS VERIFIED:", fingerprints_checked)

require(
    digest(root / "qnoid_statistics_v010.py")
    == report["analysis_software_sha256"],
    "Analysis software fingerprint mismatch"
)

require(
    digest(root / "qnoid_science_verify_v030.py")
    == report["verifier_sha256"],
    "Verifier fingerprint mismatch"
)

print("SOFTWARE FINGERPRINTS: PASS")

def independent_group(group):
    scores = []
    variances = []

    for basis in ("X", "Z"):
        measurement = group[basis]
        bits = measurement["bitstrings"]
        n = len(bits)

        require(
            dict(Counter(bits)) == measurement["counts"],
            "Raw measurement counts mismatch"
        )

        outcomes = [
            1 if bit in ("00", "11") else -1
            for bit in bits
        ]

        average = fsum(outcomes) / n

        sample_variance = fsum(
            (value - average)**2 for value in outcomes
        ) / (n - 1)

        scores.append(average)
        variances.append(sample_variance / n)

    return fsum(scores), fsum(variances)

groups_by_experiment = {}
group_checks = 0

for number in range(5, 10):
    exp = f"{number:03d}"

    files = list(root.glob(f"experiment_{exp}_*results*.json"))

    require(len(files) == 1, f"Ambiguous experiment {exp}")

    data = json.loads(files[0].read_text(encoding="utf-8"))

    recorded = next(
        e for e in report["experiments"]
        if e["experiment"] == exp
    )

    groups = {}

    for name, group in data["measurements"].items():
        score, variance = independent_group(group)

        require(
            isclose(score, recorded["groups"][name]["score"],
                    rel_tol=0, abs_tol=1e-10),
            f"Score mismatch: {exp} {name}"
        )

        require(
            isclose(variance,
                    recorded["groups"][name]["sampling_variance"],
                    rel_tol=0, abs_tol=1e-10),
            f"Variance mismatch: {exp} {name}"
        )

        groups[name] = (score, variance)
        group_checks += 1

    groups_by_experiment[exp] = groups

print("INDEPENDENT GROUP CALCULATIONS:", group_checks)

critical = NormalDist().inv_cdf(0.975)
comparison_checks = 0
numeric_checks = 0

for family in (
    "default_comparisons",
    "exploratory_random_comparisons"
):
    rows = report[family]
    independent_p = []

    for row in rows:
        groups = groups_by_experiment[row["experiment"]]
        best = groups["best"]
        label = row["comparison"]

        if label == "random_mean":
            controls = [
                value for name, value in groups.items()
                if name.startswith("random_")
            ]

            k = len(controls)

            control = (
                fsum(v[0] for v in controls) / k,
                fsum(v[1] for v in controls) / k**2
            )
        else:
            control = groups[label]

        difference = best[0] - control[0]
        se = sqrt(best[1] + control[1])
        z = difference / se
        p = erfc(abs(z) / sqrt(2))

        calculated = {
            "difference": difference,
            "se": se,
            "z": z,
            "p": p,
            "lower": difference - critical * se,
            "upper": difference + critical * se
        }

        for field, value in calculated.items():
            require(
                isclose(value, row[field],
                        rel_tol=1e-9, abs_tol=1e-15),
                f"Mismatch: {row['experiment']} {label} {field}"
            )
            numeric_checks += 1

        independent_p.append(p)
        comparison_checks += 1

    order = sorted(
        range(len(rows)),
        key=lambda i: independent_p[i]
    )

    m = len(rows)

    for rank, index in enumerate(order):
        adjusted = min(
            1.0,
            max(
                (m - j) * independent_p[order[j]]
                for j in range(rank + 1)
            )
        )

        require(
            isclose(adjusted, rows[index]["holm_p"],
                    rel_tol=1e-9, abs_tol=1e-15),
            "Holm correction mismatch"
        )

        numeric_checks += 1

    print("INDEPENDENT FAMILY VALIDATION: PASS", family)

print("\n=== INDEPENDENT STATISTICAL VALIDATION ===")
print("GROUP CALCULATIONS VERIFIED:", group_checks)
print("COMPARISONS VERIFIED:", comparison_checks)
print("COMPARISON NUMERIC CHECKS:", numeric_checks)
print("REPORT UNCHANGED:", digest(report_path) == expected_hash)

passed = (
    fingerprints_checked == 16
    and group_checks == 24
    and comparison_checks == 15
    and numeric_checks == 105
    and digest(report_path) == expected_hash
)

print("INDEPENDENT STATISTICAL VALIDATION PASS:", passed)

raise SystemExit(0 if passed else 1)
