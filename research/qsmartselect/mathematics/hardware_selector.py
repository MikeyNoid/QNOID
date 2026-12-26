import json
import hashlib
from pathlib import Path
from collections import defaultdict

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "experiments" / "experiment_003_mcx_hardware" / "benchmark_results.json"
DEST = ROOT / "experiments" / "experiment_003_mcx_hardware" / "selector_results.json"

EXPECTED_SHA256 = "c4442089d1b76a348529e9623ae8f7d8fc9d6fc1741576a3b0bb958718266780"

raw = SOURCE.read_bytes()
source_hash = hashlib.sha256(raw).hexdigest()

if source_hash != EXPECTED_SHA256:
    raise RuntimeError("Benchmark fingerprint mismatch.")

data = json.loads(raw)

if data["candidate_count"] != 32 or len(data["results"]) != 32:
    raise RuntimeError("Unexpected benchmark candidate count.")

groups = defaultdict(list)

for item in data["results"]:
    ancillas = item["raw_qubits"] - item["width"] - 1

    if ancillas < 0:
        raise RuntimeError("Invalid ancilla count.")

    item["ancillas"] = ancillas

    groups[(item["backend"], item["width"])].append(item)

def metrics(item):
    return {
        "gates": item["total_gates"],
        "depth": item["depth"],
        "two_qubit_gates": item["two_qubit_gates"],
        "ancillas": item["ancillas"],
    }

def dominates(a, b):
    av = metrics(a)
    bv = metrics(b)

    no_worse = all(av[k] <= bv[k] for k in av)
    strictly_better = any(av[k] < bv[k] for k in av)

    return no_worse and strictly_better

def pareto_frontier(candidates):
    return [
        candidate for candidate in candidates
        if not any(
            dominates(other, candidate)
            for other in candidates
            if other is not candidate
        )
    ]

results = []

for (backend, width), candidates in sorted(groups.items()):

    minima = {
        key: min(metrics(c)[key] for c in candidates)
        for key in metrics(candidates[0])
    }

    rankings = {}

    for objective in minima:
        winner = min(
            candidates,
            key=lambda c: metrics(c)[objective]
        )

        rankings[objective] = {
            "winner": winner["method"],
            "value": metrics(winner)[objective],
        }

    scored = []

    for candidate in candidates:
        values = metrics(candidate)

        score = sum(
            values[key] / max(minima[key], 1)
            for key in minima
        ) / len(minima)

        scored.append((score, candidate))

    scored.sort(key=lambda entry: (
        entry[0],
        entry[1]["method"]
    ))

    frontier = pareto_frontier(candidates)

    results.append({
        "backend": backend,
        "width": width,
        "candidate_count": len(candidates),
        "pareto_frontier": [
            c["method"] for c in frontier
        ],
        "objective_winners": rankings,
        "balanced_winner": scored[0][1]["method"],
        "balanced_score": round(scored[0][0], 8),
        "ranked_candidates": [
            {
                "method": candidate["method"],
                "score": round(score, 8),
                **metrics(candidate),
            }
            for score, candidate in scored
        ],
    })

payload = {
    "experiment": "QS-SCO-024",
    "version": "0.1.0",
    "source_sha256": source_hash,
    "scoring": "Equal-weight normalised arithmetic mean",
    "objectives": [
        "gates",
        "depth",
        "two_qubit_gates",
        "ancillas",
    ],
    "groups_tested": len(results),
    "results": results,
}

encoded = json.dumps(
    payload, indent=2, sort_keys=True
).encode("utf-8")

DEST.write_bytes(encoded)

check = json.loads(DEST.read_text(encoding="utf-8"))

assert len(check["results"]) == 8
assert all(r["candidate_count"] == 4 for r in check["results"])

print("QS-SCO-024: INTELLIGENT HARDWARE SELECTOR")
print("SOURCE FINGERPRINT:", source_hash)
print("GROUPS ANALYSED:", len(results))

for result in results:
    print("\nBACKEND:", result["backend"])
    print("WIDTH:", result["width"])
    print("PARETO:", result["pareto_frontier"])
    print("MINIMUM GATES:", result["objective_winners"]["gates"]["winner"])
    print("MINIMUM DEPTH:", result["objective_winners"]["depth"]["winner"])
    print("MINIMUM TWO-QUBIT:", result["objective_winners"]["two_qubit_gates"]["winner"])
    print("MINIMUM ANCILLAS:", result["objective_winners"]["ancillas"]["winner"])
    print("BALANCED WINNER:", result["balanced_winner"])
    print("BALANCED SCORE:", result["balanced_score"])

print("\nGROUPS VALIDATED:", len(check["results"]))
print("RESULT JSON: PASS")
print("SAVED:", DEST)
print("OVERALL: PASS")
