import os
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
os.chdir(PROJECT_ROOT)
sys.path.insert(0, str(PROJECT_ROOT))

import json
import random
import tempfile
import subprocess
import sys
from pathlib import Path
from datetime import datetime, timezone
import smartselect_v030 as ss

source = Path("experiment_008_plan_20261221T205516013159Z.json")
plan = json.loads(source.read_text(encoding="utf-8-sig"))

ranked = {}
for row in sorted(
    plan["eligible_calibrations"],
    key=lambda r: (r["score"], r["pair"])
):
    ranked.setdefault(tuple(sorted(row["pair"])), row)

ranks = list(ranked.values())

default = plan["groups"]["default"]
best = ranks[0]
worst = ranks[-1]

excluded = {
    tuple(sorted(r["pair"]))
    for r in (default, best, worst)
}

rng = random.Random(5005)

selected = ss.select_random_pairs(
    ranks, excluded, 5, rng
)

groups = {"default": default, "best": best}

for i, row in enumerate(selected, 1):
    groups[f"random_{i:02d}"] = row

groups["worst"] = worst

templates = {
    c["basis"]: c
    for c in plan["submission_order"]
    if c["group"] == "best"
}

order = []

for group, row in groups.items():
    target = row["pair"]

    for basis in ("Z", "X"):
        template = templates[basis]
        mapping = dict(zip(template["layout"], target))

        gates = [
            {
                "gate": g["gate"],
                "qubits": [mapping[q] for q in g["qubits"]],
                "params": g["params"]
            }
            for g in template["gates"]
        ]

        order.append({
            "group": group,
            "basis": basis,
            "layout": target,
            "gates": gates
        })

rng.shuffle(order)

plan.update({
    "experiment": "999",
    "version": "0.3.0",
    "backend": "SYNTHETIC_TEST_ONLY",
    "seed": 5005,
    "shots_per_circuit": 1000,
    "random_pair_count": 5,
    "random_selection_algorithm":
        "python_random_sample_without_replacement",
    "python_version": __import__("platform").python_version(),
    "groups": groups,
    "submission_order": order,
    "limitations":
        "SYNTHETIC TEST ONLY. No quantum hardware execution."
})

matching = {
    "default": 950,
    "best": 980,
    "random_01": 960,
    "random_02": 940,
    "random_03": 980,
    "random_04": 970,
    "random_05": 990,
    "worst": 500
}

measurements = {}
summary = {}

for group in groups:
    measurements[group] = {}

    for basis in ("Z", "X"):
        k = matching[group]

        counts = {
            "00": k // 2,
            "11": k - k // 2,
            "01": (1000 - k) // 2,
            "10": (1000 - k) - (1000 - k) // 2
        }

        bits = [
            bit
            for bit, count in counts.items()
            for _ in range(count)
        ]

        measurements[group][basis] = {
            "counts": counts,
            "bitstrings": bits,
            **ss.metrics(counts)
        }

    values = list(measurements[group].values())
    score = sum(v["correlation"] for v in values)
    low = sum(v["correlation_interval"][0] for v in values)
    high = sum(v["correlation_interval"][1] for v in values)

    summary[group] = {
        "score": score,
        "lower_bound": low,
        "upper_bound": high,
        "witness_positive": bool(low > 1)
    }

comparison = ss.compare_random(summary)

job_id = "SYNTHETIC-NOT-AN-IBM-JOB"

folder = Path(tempfile.mkdtemp(
    prefix="QNOID-v030-synthetic-"
))

plan_path = folder / "synthetic_plan.json"
job_path = folder / "synthetic_job.json"
results_path = folder / "synthetic_results.json"

ss.save(plan_path, plan)

ss.save(job_path, {
    "job_id": job_id,
    "plan": plan_path.name
})

ss.save(results_path, {
    "plan": plan,
    "job_id": job_id,
    "recorded_utc": datetime.now(timezone.utc).isoformat(),
    "measurements": measurements,
    "summary": summary,
    "random_comparison": comparison
})

print("\n=== SYNTHETIC RANDOM COMPARISON ===")
print(json.dumps(comparison, indent=2))

print("\n=== INDEPENDENT VERIFICATION ===")

result = subprocess.run([
    sys.executable,
    "qnoid_science_verify_v030.py",
    "--plan", str(plan_path),
    "--job", str(job_path),
    "--results", str(results_path)
])

print("\nSYNTHETIC FOLDER:", folder)
print("VERIFIER EXIT CODE:", result.returncode)
print("SYNTHETIC INTEGRATION PASS:", result.returncode == 0)

sys.exit(result.returncode)
