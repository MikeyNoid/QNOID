"""QNOID Scientific Evidence Verifier v0.1.0."""

import argparse
import hashlib
import json
from pathlib import Path
from collections import Counter
from math import isclose
from scipy.stats import binomtest


def check(condition, message):
    if not condition:
        raise ValueError(message)


def verify(path):
    fingerprint = path.with_suffix(".sha256")
    expected = fingerprint.read_text().split()[0].lower()
    actual = hashlib.sha256(path.read_bytes()).hexdigest()
    check(expected == actual, "SHA-256 mismatch")

    print("QNOID Scientific Verifier v0.1.0")
    print("SHA-256: PASS")

    d = json.loads(path.read_text(encoding="utf-8-sig"))
    plan = d["plan"]
    shots = plan["shots_per_circuit"]

    print("Experiment:", plan["experiment"])
    print("Backend:", plan["backend"])
    print("Software:", plan["version"])
    print("Job ID:", d["job_id"])
    print()

    total = 0
    scores = {}
    groups = ["best", "random", "default", "worst"]

    check(set(d["measurements"]) == set(groups),
          "Unexpected measurement groups")

    for group in groups:
        score = lower = upper = 0.0

        check(set(d["measurements"][group]) == {"X", "Z"},
              "Unexpected measurement bases")

        for basis in ["X", "Z"]:
            m = d["measurements"][group][basis]
            counts = m["counts"]
            bits = m["bitstrings"]

            check(set(counts) <= {"00", "01", "10", "11"},
                  "Invalid measurement outcomes")
            check(Counter(bits) == counts,
                  "Bitstring/count mismatch")

            n = sum(counts.values())
            check(n == shots and len(bits) == n,
                  "Incorrect shot count")

            matching = counts.get("00", 0) + counts.get("11", 0)
            correlation = 2 * matching / n - 1

            ci = binomtest(matching, n).proportion_ci(
                confidence_level=0.975, method="exact"
            )

            score += correlation
            lower += 2 * ci.low - 1
            upper += 2 * ci.high - 1
            total += n

            print(f"{group:8} {basis}: {n} shots, "
                  f"correlation={correlation:.3f} PASS")

        saved = d["summary"][group]

        check(isclose(score, saved["score"], abs_tol=1e-10),
              "Score mismatch")
        check(isclose(lower, saved["lower_bound"], abs_tol=1e-10),
              "Lower confidence bound mismatch")
        check(isclose(upper, saved["upper_bound"], abs_tol=1e-10),
              "Upper confidence bound mismatch")
        check((lower > 1) == saved["witness_positive"],
              "Witness classification mismatch")

        scores[group] = score

        print(f"{group:8} SCORE={score:.3f} "
              f"INTERVAL=[{lower:.6f}, {upper:.6f}] PASS")

    check(total == 8 * shots, "Total shot count mismatch")

    print()
    print("Total measurements verified:", total)

    ranking = sorted(scores, key=scores.get, reverse=True)
    print("Observed ranking:", " > ".join(ranking))

    if scores["default"] != 0:
        improvement = (
            (scores["best"] - scores["default"])
            / scores["default"] * 100
        )
        print(f"Relative improvement: {improvement:.2f}%")

    print("ALL SCIENTIFIC CHECKS PASSED")
    print("Scope: local integrity and calculation consistency.")
    print("Independent quantum provenance is not established.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(
        description="QNOID Scientific Evidence Verifier v0.1.0"
    )
    parser.add_argument("results", type=Path)
    args = parser.parse_args()

    try:
        verify(args.results)
    except Exception as exc:
        print("VERIFICATION FAILED:", exc)
        raise SystemExit(1)
