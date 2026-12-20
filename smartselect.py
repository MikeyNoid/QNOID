"""QNOID SmartSelect v0.1 — two-qubit calibration-aware experiment.

Preview only by default. Pass --run to request a paired hardware experiment
after reviewing the selection. API keys are entered privately, never saved.
This is an educational prototype, not a validated entanglement witness.
"""
from __future__ import annotations

import argparse
from datetime import datetime, timezone
from getpass import getpass
import hashlib
import json
from math import isfinite
from pathlib import Path


def valid_error(props):
    error = getattr(props, "error", None)
    return error is not None and isfinite(error) and 0 <= error <= 1


def rank_pairs(target):
    """Rank distinct connected CZ pairs by CZ error + both readout errors."""
    if "measure" not in target or "cz" not in target:
        raise ValueError("This prototype requires measurement and CZ calibration data.")
    readout = {
        q[0]: p.error
        for q, p in target["measure"].items()
        if q is not None and len(q) == 1 and valid_error(p)
    }
    best_by_pair = {}
    for qubits, props in target["cz"].items():
        if qubits is None or len(qubits) != 2 or not valid_error(props):
            continue
        a, b = qubits
        if a == b or a not in readout or b not in readout:
            continue
        score = float(props.error + readout[a] + readout[b])
        key = tuple(sorted((a, b)))
        entry = (score, a, b)
        if key not in best_by_pair or entry < best_by_pair[key]:
            best_by_pair[key] = entry
    return sorted(best_by_pair.values())


def matching_rate(counts):
    total = sum(counts.values())
    if total <= 0:
        raise ValueError("No measurements returned.")
    return (counts.get("00", 0) + counts.get("11", 0)) / total


def save_record(record):
    # Exclusive creation prevents accidental replacement of earlier experiments.
    stamp = record["recorded_utc"].replace(":", "").replace("-", "").replace(".", "")
    path = Path(f"smartselect_{stamp}.json")
    data = (json.dumps(record, indent=2, sort_keys=True) + "\n").encode("utf-8")
    with path.open("xb") as f:
        f.write(data)
    digest = hashlib.sha256(data).hexdigest()
    path.with_suffix(".sha256").write_text(f"{digest}  {path.name}\n", encoding="utf-8")
    print(f"Saved: {path.resolve()}")
    print(f"SHA-256: {digest}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--backend", default="ibm_fez", help="IBM QPU name")
    parser.add_argument("--run", action="store_true", help="Enable hardware submission after confirmation")
    parser.add_argument("--shots", type=int, default=1000, help="Shots per circuit (default 1000)")
    args = parser.parse_args()
    if not 1 <= args.shots <= 4096:
        parser.error("--shots must be between 1 and 4096")

    from qiskit import QuantumCircuit
    from qiskit.transpiler import generate_preset_pass_manager
    from qiskit_ibm_runtime import QiskitRuntimeService
    from qiskit_ibm_runtime.executor_sampler import Sampler

    key = getpass("Enter IBM API key (hidden): ")
    if not key.strip():
        parser.error("An IBM API key is required.")
    service = QiskitRuntimeService(
        channel="ibm_quantum_platform",
        token=key.strip(),
        plans_preference=["open"],
        region="us-east",
    )
    del key
    backend = service.backend(args.backend)
    print(f"\nBackend: {backend.name} | Open Plan requested")
    pairs = rank_pairs(backend.target)
    if not pairs:
        raise RuntimeError("No usable CZ pairs with complete calibration data were found.")
    print("\nTop distinct physical qubit pairs (lower score is better):")
    for score, a, b in pairs[:5]:
        print(f"  [{a}, {b}]  score: {score:.4%}")
    selected_score, a, b = pairs[0]

    bell = QuantumCircuit(2)
    bell.h(0)
    bell.cx(0, 1)
    bell.measure_all()

    baseline = generate_preset_pass_manager(
        backend=backend, optimization_level=1, seed_transpiler=7
    ).run(bell)
    optimised = generate_preset_pass_manager(
        backend=backend, optimization_level=1, initial_layout=[a, b], seed_transpiler=7
    ).run(bell)
    baseline_pair = baseline.layout.final_index_layout()
    selected_pair = optimised.layout.final_index_layout()
    print(f"Default transpiler layout: {baseline_pair}")
    print(f"SmartSelect layout: {selected_pair}")
    if set(baseline_pair) == set(selected_pair):
        print("Note: both layouts use the same physical pair; this is not a distinct-pair comparison.")
    if not args.run:
        print("\nPreview complete. No hardware job submitted.")
        print("Run again with --run to compare these layouts on real hardware.")
        return

    print(f"\nReady to submit 2 circuits with {args.shots:,} shots each.")
    if input("Type RUN to confirm (anything else cancels): ").strip() != "RUN":
        print("Cancelled. No hardware job submitted.")
        return

    job = Sampler(mode=backend).run([baseline, optimised], shots=args.shots)
    print(f"Job ID: {job.job_id()}")
    print("Waiting for IBM Quantum...")
    results = job.result()
    default_data = results[0].data.meas
    selected_data = results[1].data.meas
    default_counts = default_data.get_counts()
    selected_counts = selected_data.get_counts()
    default_match = matching_rate(default_counts)
    selected_match = matching_rate(selected_counts)
    print(f"Default: {default_counts} | matching {default_match:.1%}")
    print(f"Selected: {selected_counts} | matching {selected_match:.1%}")
    print(f"Change: {(selected_match - default_match) * 100:+.1f} percentage points")

    save_record({
        "experiment": "QNOID SmartSelect",
        "version": "0.1",
        "recorded_utc": datetime.now(timezone.utc).isoformat(),
        "source": "IBM Quantum hardware",
        "backend": backend.name,
        "job_id": job.job_id(),
        "shots_per_circuit": args.shots,
        "baseline_layout": baseline_pair,
        "selected_layout": selected_pair,
        "selected_calibration_score": selected_score,
        "baseline_counts": default_counts,
        "selected_counts": selected_counts,
        "baseline_bitstrings": default_data.get_bitstrings(),
        "selected_bitstrings": selected_data.get_bitstrings(),
        "baseline_matching_rate": default_match,
        "selected_matching_rate": selected_match,
        "limitations": "Heuristic score, not an error prediction; matching Z measurements alone do not prove entanglement. Hashes do not establish quantum origin.",
    })


if __name__ == "__main__":
    main()
