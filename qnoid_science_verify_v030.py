"""QNOID Scientific Evidence Verifier v0.3.0."""
import argparse
import hashlib
import json
import math
import re
import random
from collections import Counter
from pathlib import Path
from scipy.stats import binomtest
VERSION = "0.3.0"
GROUPS = {"best", "random", "default", "worst"}
BASES = {"X", "Z"}
OUTCOMES = {"00", "01", "10", "11"}
def check(condition, message):
    if not condition:
        raise ValueError(message)
def unique_keys(pairs):
    result = {}
    for key, value in pairs:
        check(key not in result, f"Duplicate JSON key: {key}")
        result[key] = value
    return result
def reject_constant(value):
    raise ValueError(f"Invalid JSON constant: {value}")
def load_verified(path):
    raw = path.read_bytes()
    fingerprint = path.with_suffix(".sha256")
    expected = fingerprint.read_text(
        encoding="utf-8-sig"
    ).split()[0].lower()
    check(
        re.fullmatch(r"[0-9a-f]{64}", expected) is not None,
        f"Invalid fingerprint: {path.name}"
    )
    actual = hashlib.sha256(raw).hexdigest()
    check(actual == expected, f"SHA-256 mismatch: {path.name}")
    data = json.loads(
        raw.decode("utf-8-sig"),
        object_pairs_hook=unique_keys,
        parse_constant=reject_constant
    )
    check(type(data) is dict, "Expected JSON object")
    print(f"SHA-256 PASS: {path.name}")
    return data
def integer(value, name, minimum=0):
    check(
        type(value) is int and value >= minimum,
        f"Invalid integer: {name}"
    )
    return value
def number(value, name):
    check(
        type(value) in (int, float) and math.isfinite(value),
        f"Invalid number: {name}"
    )
    return value
def close(actual, expected, name):
    number(expected, name)
    check(
        math.isclose(
            actual, expected,
            rel_tol=0.0, abs_tol=1e-10
        ),
        f"{name} mismatch"
    )
def pair(value):
    check(
        type(value) is list and len(value) == 2,
        "Invalid qubit pair"
    )
    for q in value:
        integer(q, "qubit")
    check(value[0] != value[1], "Repeated qubit")
    return tuple(sorted(value))
def calibration(row):
    p = pair(row["pair"])
    cz = number(row["cz_error"], "CZ error")
    readout = row["readout_errors"]
    check(
        type(readout) is list and len(readout) == 2,
        "Invalid readout errors"
    )
    errors = [cz] + [
        number(v, "readout error") for v in readout
    ]
    check(
        all(0 <= v <= 1 for v in errors),
        "Calibration error outside valid range"
    )
    score = sum(errors)
    close(score, row["score"], "Calibration score")
    return p, score
def expected_groups(plan):
    if plan["version"] != "0.3.0":
        return ["default", "best", "random", "worst"]
    count = integer(plan["random_pair_count"], "random pair count", 1)
    check(count <= 20, "Too many random pairs")
    check(
        plan["random_selection_algorithm"]
        == "python_random_sample_without_replacement",
        "Unsupported random selection algorithm"
    )
    check(
        type(plan["python_version"]) is str
        and bool(plan["python_version"].strip()),
        "Missing Python version"
    )
    return (
        ["default", "best"]
        + [f"random_{i:02d}" for i in range(1, count + 1)]
        + ["worst"]
    )
def verify_methodology(plan):
    group_order = expected_groups(plan)
    expected = set(group_order)
    rows = plan["eligible_calibrations"]
    check(type(rows) is list and rows, "Missing calibrations")
    ranked = {}
    for row in rows:
        calibration(row)
    for row in sorted(
        rows,
        key=lambda r: (r["score"], r["pair"])
    ):
        p = pair(row["pair"])
        ranked.setdefault(p, row)
    ranks = list(ranked.values())
    check(
        len(ranks) >= len(expected),
        "Insufficient distinct calibration pairs"
    )
    groups = plan["groups"]
    check(type(groups) is dict and set(groups) == expected, "Invalid plan groups")
    selected = {}
    for group in group_order:
        row = groups[group]
        p, score = calibration(row)
        check(p in ranked, "Selected pair not eligible")
        check(
            json.dumps(row, sort_keys=True)
            == json.dumps(ranked[p], sort_keys=True),
            "Selected calibration mismatch"
        )
        selected[group] = p
    check(
        len(set(selected.values())) == len(expected),
        "Selection groups are not distinct"
    )
    default_key = selected["default"]
    best = ranks[0]
    worst = ranks[-1]
    excluded = {
        default_key,
        pair(best["pair"]),
        pair(worst["pair"])
    }
    check(
        len(excluded) == 3,
        "Default overlaps best or worst"
    )
    candidates = [
        row for row in ranks
        if pair(row["pair"]) not in excluded
    ]
    rng = random.Random(plan["seed"])
    reproduced = {
        "default": ranked[default_key],
        "best": best
    }
    if plan["version"] == "0.3.0":
        count = plan["random_pair_count"]
        check(len(candidates) >= count, "Insufficient random candidates")
        sampled = rng.sample(candidates, count)
        for i, row in enumerate(sampled, 1):
            reproduced[f"random_{i:02d}"] = row
    else:
        reproduced["random"] = rng.choice(candidates)
    reproduced["worst"] = worst
    for group in group_order:
        check(
            json.dumps(reproduced[group], sort_keys=True)
            == json.dumps(groups[group], sort_keys=True),
            f"Selection replay mismatch: {group}"
        )
        print(
            f"Selection replay PASS: {group} "
            f"{reproduced[group]['pair']}"
        )
    print(f"Unique physical pairs: {len(ranks)}")
    print(f"Random candidates: {len(candidates)}")
    print(f"Selection replay: {len(expected)}/{len(expected)} PASS")
    order = plan["submission_order"]
    check(
        type(order) is list and len(order) == 2 * len(expected),
        "Invalid circuit count"
    )
    if plan["version"] == "0.3.0":
        expected_order = [
            (group, basis)
            for group in group_order
            for basis in ("Z", "X")
        ]
        rng.shuffle(expected_order)
        actual_order = [
            (c["group"], c["basis"]) for c in order
        ]
        check(
            actual_order == expected_order,
            "Submission order replay mismatch"
        )
        print("Submission order replay: PASS")
    seen = set()
    for circuit in order:
        group = circuit["group"]
        basis = circuit["basis"]
        check(group in expected, "Invalid circuit group")
        check(basis in BASES, "Invalid circuit basis")
        check((group, basis) not in seen, "Duplicate circuit")
        seen.add((group, basis))
        layout = pair(circuit["layout"])
        check(
            layout == selected[group],
            "Circuit layout mismatch"
        )
        gates = circuit["gates"]
        check(type(gates) is list and gates, "Missing gates")
        measured = []
        cz_count = 0
        for gate in gates:
            name = gate["gate"]
            qubits = gate["qubits"]
            params = gate["params"]
            check(
                name in {"rz", "sx", "cz", "measure"},
                "Unexpected gate"
            )
            check(
                type(qubits) is list and qubits,
                "Invalid gate qubits"
            )
            for q in qubits:
                integer(q, "gate qubit")
                check(q in layout, "Gate outside layout")
            check(type(params) is list, "Invalid gate parameters")
            if name == "cz":
                check(pair(qubits) == layout, "Invalid CZ pair")
                cz_count += 1
            else:
                check(len(qubits) == 1, "Invalid gate arity")
            if name == "rz":
                check(
                    len(params) == 1
                    and type(params[0]) is str
                    and math.isfinite(float(params[0])),
                    "Invalid rotation parameter"
                )
            else:
                check(not params, "Unexpected gate parameters")
            if name == "measure":
                measured.extend(qubits)
        check(cz_count == 1, "Incorrect CZ gate count")
        check(sorted(measured) == list(layout),
              "Incorrect measured qubits")
    check(
        seen == {(g, b) for g in expected for b in BASES},
        "Incomplete circuit coverage"
    )
    print(f"Calibration entries verified: {len(rows)}")
    print("Methodology consistency: PASS")
def verify_science(results, shots):
    group_order = expected_groups(results["plan"])
    expected = set(group_order)
    recalculated = {}
    measurements = results["measurements"]
    summary = results["summary"]
    check(type(measurements) is dict and set(measurements) == expected,
          "Unexpected measurement groups")
    check(type(summary) is dict and set(summary) == expected,
          "Unexpected summary groups")
    total = 0
    for group in group_order:
        score = lower = upper = 0.0
        check(set(measurements[group]) == BASES,
              "Unexpected measurement bases")
        for basis in ["X", "Z"]:
            m = measurements[group][basis]
            counts = m["counts"]
            bits = m["bitstrings"]
            check(type(counts) is dict, "Invalid counts")
            check(set(counts) <= OUTCOMES,
                  "Invalid measurement outcomes")
            for value in counts.values():
                integer(value, "measurement count")
            check(type(bits) is list, "Invalid bitstrings")
            check(
                all(type(b) is str and b in OUTCOMES for b in bits),
                "Invalid raw bitstring"
            )
            check(Counter(bits) == counts,
                  "Bitstring/count mismatch")
            n = sum(counts.values())
            check(n == shots and len(bits) == n,
                  "Incorrect shot count")
            check(integer(m["shots"], "recorded shots", 1) == n,
                  "Recorded shot count mismatch")
            matching = counts.get("00", 0) + counts.get("11", 0)
            rate = matching / n
            correlation = 2 * rate - 1
            ci = binomtest(matching, n).proportion_ci(
                confidence_level=0.975,
                method="exact"
            )
            lo = 2 * ci.low - 1
            hi = 2 * ci.high - 1
            close(rate, m["matching_rate"], "Matching rate")
            close(correlation, m["correlation"], "Correlation")
            interval = m["correlation_interval"]
            check(
                type(interval) is list and len(interval) == 2,
                "Invalid correlation interval"
            )
            close(lo, interval[0], "Correlation lower bound")
            close(hi, interval[1], "Correlation upper bound")
            score += correlation
            lower += lo
            upper += hi
            total += n
            print(f"{group:8} {basis}: {n} shots PASS")
        saved = summary[group]
        close(score, saved["score"], "Score")
        close(lower, saved["lower_bound"], "Lower confidence bound")
        close(upper, saved["upper_bound"], "Upper confidence bound")
        witness = saved["witness_positive"]
        check(type(witness) is bool,
              "Invalid witness classification type")
        check(witness == (lower > 1),
              "Witness classification mismatch")
        recalculated[group] = score
        print(f"{group:8} SCORE={score:.3f} PASS")
    check(
        total == 2 * len(expected) * shots,
        "Total shot count mismatch"
    )
    if results["plan"]["version"] == "0.3.0":
        verify_random_comparison(results, recalculated)
    else:
        check(
            "random_comparison" not in results,
            "Unexpected expanded comparison statistics"
        )
    print(f"Total measurements verified: {total}")
    print("Scientific consistency: PASS")
def verify_random_comparison(results, recalculated):
    scores = sorted(
        value for group, value in recalculated.items()
        if group.startswith("random_")
    )
    n = len(scores)
    check(n > 0, "Missing random scores")
    average = math.fsum(scores) / n
    middle = n // 2
    med = (
        scores[middle] if n % 2
        else (scores[middle - 1] + scores[middle]) / 2
    )
    spread = (
        math.sqrt(
            math.fsum((s - average) ** 2 for s in scores)
            / (n - 1)
        ) if n > 1 else None
    )
    best = recalculated["best"]
    expected = {
        "count": n,
        "mean": average,
        "median": med,
        "minimum": scores[0],
        "maximum": scores[-1],
        "sample_stddev": spread,
        "best_minus_random_mean": best - average,
        "best_minus_random_median": best - med,
        "random_pairs_outperformed": sum(best > s for s in scores),
        "random_pairs_tied": sum(best == s for s in scores),
        "random_pairs_outperforming_best": sum(s > best for s in scores)
    }
    saved = results["random_comparison"]
    check(
        type(saved) is dict and set(saved) == set(expected),
        "Invalid random comparison fields"
    )
    for key, value in expected.items():
        if value is None:
            check(saved[key] is None, f"{key} must be null")
        elif type(value) is int:
            check(
                integer(saved[key], key) == value,
                f"{key} mismatch"
            )
        else:
            close(value, saved[key], key)
        print(f"Random statistic PASS: {key}")
    print("Random comparison statistics: PASS")
def verify_reconstruction(
    plan_path, job_path, raw_path,
    plan, job, raw, results, shots
):
    print()
    print("=== RECONSTRUCTION VERIFICATION ===")
    paths = [plan_path, job_path, raw_path]
    check(
        len({p.name for p in paths}) == 3,
        "Duplicate source filenames"
    )
    expected_sources = {
        p.name: hashlib.sha256(p.read_bytes()).hexdigest()
        for p in paths
    }
    check(
        results["source_fingerprints"] == expected_sources,
        "Reconstruction source fingerprints mismatch"
    )
    for name in expected_sources:
        print("Source fingerprint PASS:", name)
    check(
        raw["job_id"] == job["job_id"] == results["job_id"],
        "Reconstruction job ID mismatch"
    )
    check(
        results["experiment"] == plan["experiment"],
        "Reconstruction experiment mismatch"
    )
    check(
        results["execution_version"] == plan["version"] == "0.2",
        "Execution version mismatch"
    )
    check(
        results["reconstruction_version"] == "0.2.1",
        "Unsupported reconstruction version"
    )
    check(
        results["recovered_from_existing_job"] is True,
        "Invalid recovery flag"
    )
    check(
        results["limitations"] == plan["limitations"],
        "Reconstruction limitations mismatch"
    )
    print("Reconstruction metadata: PASS")
    circuits = raw["circuits"]
    order = plan["submission_order"]
    check(
        type(circuits) is list
        and len(circuits) == len(order) == 8,
        "Reconstruction circuit count mismatch"
    )
    total = 0
    seen = set()
    for index, circuit in enumerate(circuits):
        check(
            type(circuit["index"]) is int
            and circuit["index"] == index,
            "Reconstruction circuit index mismatch"
        )
        planned = order[index]
        group = planned["group"]
        basis = planned["basis"]
        check(
            group in GROUPS and basis in BASES,
            "Invalid reconstruction circuit assignment"
        )
        check(
            (group, basis) not in seen,
            "Duplicate reconstruction circuit assignment"
        )
        seen.add((group, basis))
        measurement = results["measurements"][group][basis]
        counts = circuit["counts"]
        bits = circuit["bitstrings"]
        check(
            type(counts) is dict
            and set(counts).issubset(OUTCOMES),
            "Invalid raw counts"
        )
        for count in counts.values():
            integer(count, "raw count")
        check(
            type(bits) is list
            and all(
                type(bit) is str and bit in OUTCOMES
                for bit in bits
            ),
            "Invalid raw bitstrings"
        )
        check(
            json.dumps(counts, sort_keys=True)
            == json.dumps(
                measurement["counts"], sort_keys=True
            ),
            f"Reconstruction counts mismatch: {group} {basis}"
        )
        check(
            bits == measurement["bitstrings"],
            f"Reconstruction bitstring mismatch: {group} {basis}"
        )
        check(
            Counter(bits) == counts,
            "Raw bitstring/count mismatch"
        )
        check(
            json.dumps(measurement["layout"])
            == json.dumps(planned["layout"]),
            f"Reconstruction layout mismatch: {group} {basis}"
        )
        n = len(bits)
        check(
            n == shots
            and integer(
                measurement["shots"], "measurement shots", 1
            ) == shots,
            "Reconstruction shot count mismatch"
        )
        total += n
        print(
            f"Reconstruction circuit {index}: "
            f"{group:8} {basis} {n} shots PASS"
        )
    check(
        seen == {
            (group, basis)
            for group in GROUPS
            for basis in BASES
        },
        "Incomplete reconstruction circuit coverage"
    )
    check(
        total == 8 * shots
        and integer(
            results["total_shots"], "total shots", 1
        ) == total,
        "Reconstruction total shot count mismatch"
    )
    print("Reconstructed measurements verified:", total)
    print("Reconstruction consistency: PASS")
def verify(plan_path, job_path, results_path, raw_path=None):
    print(f"QNOID Scientific Verifier v{VERSION}")
    plan = load_verified(plan_path)
    job = load_verified(job_path)
    results = load_verified(results_path)
    reconstructed = raw_path is not None
    raw = load_verified(raw_path) if reconstructed else None
    print("Cryptographic integrity: PASS")
    if reconstructed:
        check(
            plan["version"] == "0.2",
            "Unsupported reconstructed execution version"
        )
        print("Verification mode: RECONSTRUCTION")
    else:
        check(
            plan["version"] in {"0.2.2", "0.3.0"},
            "Unsupported standard version or missing --raw"
        )
        check(
            not any(
                key in results
                for key in [
                    "reconstruction_version",
                    "source_fingerprints",
                    "recovered_from_existing_job"
                ]
            ),
            "Reconstructed evidence requires --raw"
        )
        print("Verification mode: STANDARD")
    check(
        type(plan["experiment"]) is str
        and re.fullmatch(r"[0-9]{3}", plan["experiment"])
        and 1 <= int(plan["experiment"]) <= 999,
        "Invalid experiment identifier"
    )
    integer(plan["seed"], "seed")
    shots = integer(plan["shots_per_circuit"], "shots", 1)
    check(
        type(plan["backend"]) is str and plan["backend"].strip(),
        "Invalid backend"
    )
    print("Core structural validation: PASS")
    check(
        json.dumps(plan, sort_keys=True)
        == json.dumps(results["plan"], sort_keys=True),
        "Embedded plan mismatch"
    )
    check(
        type(job["job_id"]) is str and job["job_id"].strip(),
        "Invalid job identifier"
    )
    check(
        job["job_id"] == results["job_id"],
        "Job ID mismatch"
    )
    check(
        job["plan"] == plan_path.name,
        "Job plan filename mismatch"
    )
    print("Cross-file consistency: PASS")
    print("Experiment:", plan["experiment"])
    print("Backend:", plan["backend"])
    print("Job ID:", job["job_id"])
    verify_methodology(plan)
    if reconstructed:
        verify_reconstruction(
            plan_path, job_path, raw_path,
            plan, job, raw, results, shots
        )
    verify_science(results, shots)
    print()
    print("ALL EVIDENCE BUNDLE CHECKS PASSED")
    print("Scope: local integrity and internal consistency.")
    print("Independent quantum provenance is not established.")
if __name__ == "__main__":
    parser = argparse.ArgumentParser(
        description=f"QNOID Scientific Verifier v{VERSION}"
    )
    parser.add_argument("--plan", required=True, type=Path)
    parser.add_argument("--job", required=True, type=Path)
    parser.add_argument("--results", required=True, type=Path)
    parser.add_argument(
        "--raw",
        type=Path,
        help="Recovered raw evidence for reconstruction mode"
    )
    args = parser.parse_args()
    try:
        verify(
            args.plan,
            args.job,
            args.results,
            args.raw
        )
    except Exception as exc:
        print("VERIFICATION FAILED:", exc)
        raise SystemExit(1)
