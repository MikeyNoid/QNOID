# QNOID Statistical Analysis Tool
# Version 0.1.0
# Retrospective comparative analysis of Experiments 005-009.
# Approximate normal tests with separate Holm corrections.

import argparse
import hashlib
import subprocess
import sys
import scipy

VERSION = "0.1.0"

def sha256(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

from pathlib import Path
from math import sqrt
from statistics import mean
from scipy.stats import norm
import json

def group_stats(group):
    score = 0.0
    variance = 0.0

    for basis in ("X", "Z"):
        counts = group[basis]["counts"]
        n = sum(counts.values())
        p = (counts.get("00", 0) + counts.get("11", 0)) / n

        score += 2 * p - 1
        variance += 4 * p * (1 - p) / (n - 1)

    return score, variance

def compare(best, control, exp, label):
    difference = best[0] - control[0]
    se = sqrt(best[1] + control[1])

    if se <= 0:
        raise ValueError("Zero standard error")

    z = difference / se
    p = float(2 * norm.sf(abs(z)))
    critical = float(norm.ppf(0.975))

    return {
        "experiment": exp,
        "comparison": label,
        "difference": difference,
        "se": se,
        "z": z,
        "p": p,
        "lower": difference - critical * se,
        "upper": difference + critical * se
    }

def holm(rows):
    ordered = sorted(rows, key=lambda row: row["p"])
    m = len(ordered)
    previous = 0.0

    for i, row in enumerate(ordered):
        adjusted = min(1.0, (m - i) * row["p"])
        previous = max(previous, adjusted)
        row["holm_p"] = previous

    return rows

parser = argparse.ArgumentParser(
    description="QNOID comparative statistical analysis"
)
parser.add_argument("--output", type=Path)
args = parser.parse_args()

if args.output is not None and args.output.exists():
    raise RuntimeError("Output file already exists")

root = Path.cwd()
verifier = root / "qnoid_science_verify_v030.py"

expected_verifier = (
    "56ec36315bfaf0ab7691c521c636d77e5d05fed899e27563377fc8196f894aa4"
)

if sha256(verifier) != expected_verifier:
    raise RuntimeError("Scientific verifier fingerprint mismatch")

primary = []
secondary = []
evidence = []
experiment_summaries = []


for number in range(5, 10):
    exp = f"{number:03d}"

    files = list(
        Path.cwd().glob(f"experiment_{exp}_*results*.json")
    )

    if len(files) != 1:
        raise RuntimeError(f"Missing or ambiguous experiment {exp}")

    plans = list(root.glob(f"experiment_{exp}_plan_*.json"))
    jobs = list(root.glob(f"experiment_{exp}_job_*.json"))

    if len(plans) != 1 or len(jobs) != 1:
        raise RuntimeError(f"Missing or ambiguous evidence: {exp}")

    inputs = [plans[0], jobs[0], files[0]]

    command = [
        sys.executable, str(verifier),
        "--plan", str(plans[0]),
        "--job", str(jobs[0]),
        "--results", str(files[0])
    ]

    if number == 5:
        raw = root / "experiment_005_recovered_raw.json"
        inputs.append(raw)
        command.extend(["--raw", str(raw)])

    fingerprints = {
        path.name: sha256(path) for path in inputs
    }

    check = subprocess.run(
        command, capture_output=True, text=True
    )

    if check.returncode != 0:
        raise RuntimeError(
            f"Scientific verification failed: {exp} "
            + check.stdout + check.stderr
        )

    for path in inputs:
        if sha256(path) != fingerprints[path.name]:
            raise RuntimeError("Evidence changed during verification")

    evidence.append({
        "experiment": exp,
        "scientific_verification": True,
        "sha256": fingerprints
    })

    print(f"EXPERIMENT {exp} EVIDENCE VERIFICATION: PASS")

    raw_bytes = files[0].read_bytes()

    if hashlib.sha256(raw_bytes).hexdigest() != fingerprints[files[0].name]:
        raise RuntimeError("Results changed before analysis")

    data = json.loads(raw_bytes)


    groups = {
        name: group_stats(group)
        for name, group in data["measurements"].items()
    }

    for name, values in groups.items():
        if abs(values[0] - data["summary"][name]["score"]) > 1e-10:
            raise RuntimeError(f"Recorded score mismatch: {exp} {name}")

    best = groups["best"]
    default = groups["default"]

    experiment_summaries.append({
        "experiment": exp,
        "backend": data["plan"]["backend"],
        "job_id": data["job_id"],
        "groups": {
            name: {
                "score": values[0],
                "sampling_variance": values[1]
            }
            for name, values in groups.items()
        },
        "relative_default_improvement_percent":
            100 * (best[0] - default[0]) / default[0]
    })


    primary.append(
        compare(best, groups["default"], exp, "default")
    )

    random_names = sorted(
        name for name in groups
        if name == "random" or name.startswith("random_")
    )

    if not random_names:
        raise RuntimeError("Missing random controls")

    for name in random_names:
        secondary.append(
            compare(best, groups[name], exp, name)
        )

    if len(random_names) > 1:
        k = len(random_names)

        random_mean = (
            mean(groups[name][0] for name in random_names),
            sum(groups[name][1] for name in random_names) / k**2
        )

        secondary.append(
            compare(best, random_mean, exp, "random_mean")
        )

def report(title, rows):
    holm(rows)

    print(f"\n=== {title} ===")

    for row in rows:
        significant = row["holm_p"] < 0.05

        print(
            f"EXP {row['experiment']} | "
            f"{row['comparison']:12s} | "
            f"diff={row['difference']:+.6f} | "
            f"p={row['p']:.6g} | "
            f"Holm p={row['holm_p']:.6g}"
        )

        print(
            f"  Unadjusted 95% CI: "
            f"[{row['lower']:.6f}, {row['upper']:.6f}]"
        )

        print("  ADJUSTED SIGNIFICANCE:", significant)

    positive = sum(
        row["holm_p"] < 0.05 and row["difference"] > 0
        for row in rows
    )

    print("TOTAL COMPARISONS:", len(rows))
    print("SIGNIFICANT POSITIVE DIFFERENCES:", positive)

report("PRIMARY FAMILY - DEFAULT COMPARISONS", primary)
report("EXPLORATORY FAMILY - RANDOM COMPARISONS", secondary)

print("\n=== MULTIPLE COMPARISON PROTOTYPE ===")
print("PRIMARY COMPARISONS:", len(primary))
print("EXPLORATORY COMPARISONS:", len(secondary))
print("TOTAL COMPARISONS:", len(primary) + len(secondary))
print(
    "STATISTICAL PROTOTYPE PASS:",
    len(primary) == 5 and len(secondary) == 10
)


if len(primary) != 5 or len(secondary) != 10:
    raise RuntimeError("Unexpected comparison count")

report_data = {
    "software": "QNOID Statistical Analysis Tool",
    "version": VERSION,
    "python_version": sys.version,
    "scipy_version": scipy.__version__,
    "methodology": {
        "analysis_type": "retrospective",
        "test": "two-sided approximate normal test",
        "alpha": 0.05,
        "confidence_level": 0.95,
        "confidence_intervals": "unadjusted",
        "multiple_comparisons": "Holm",
        "correction_families": "default and random separately"
    },
    "limitations": [
        "Assumes independent measurement sampling.",
        "Normal approximation may be imperfect near boundaries.",
        "Hardware drift and measurement dependence are not modelled.",
        "Repeated calibration conditions limit generalisability.",
        "Random mean applies only to the sampled control pairs.",
        "Analysis choices were retrospective, not preregistered.",
        "Local verification does not authenticate IBM provenance.",
        "No correction jointly across both comparison families."
    ],
    "verifier_sha256": expected_verifier,
    "analysis_software_sha256": sha256(Path(__file__)),
    "evidence": evidence,
    "experiments": experiment_summaries,
    "default_comparisons": primary,
    "exploratory_random_comparisons": secondary,
    "summary": {
        "verified_experiments": len(evidence),
        "default_comparisons": len(primary),
        "random_comparisons": len(secondary),
        "significant_positive_default": sum(
            r["holm_p"] < 0.05 and r["difference"] > 0
            for r in primary
        ),
        "significant_positive_random": sum(
            r["holm_p"] < 0.05 and r["difference"] > 0
            for r in secondary
        ),
        "mean_relative_default_improvement_percent": mean(
            e["relative_default_improvement_percent"]
            for e in experiment_summaries
        )
    }
}

if args.output is not None:
    payload = json.dumps(
        report_data, indent=2, sort_keys=True, allow_nan=False
    ) + chr(10)

    with args.output.open("x", encoding="utf-8", newline=chr(10)) as f:
        f.write(payload)

    print("STATISTICAL REPORT:", args.output)
    print("REPORT SHA256:", sha256(args.output))

print("STATISTICAL ANALYSIS COMPLETE: True")
