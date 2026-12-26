import json
import math
import statistics
from datetime import datetime, timezone
from pathlib import Path


TWO_QUBIT_PRIORITY = ("cz",)
SINGLE_QUBIT_GATES = ("sx", "x", "rx")


def _properties(target, operation, qargs):
    try:
        return target[operation].get(tuple(qargs))
    except (KeyError, TypeError, AttributeError):
        return None


def _metric(properties, name):
    value = getattr(properties, name, None)
    if value is None:
        return None
    value = float(value)
    if not math.isfinite(value) or value < 0:
        return None
    return value


def _average(values, default):
    return sum(values) / len(values) if values else default


def select_hardware_profile(backend, target_qubits=15, top_k=10):
    """
    Independently rank connected hardware regions without a workload.

    Returns a reusable hardware profile. No hardware job is submitted.
    """

    target = backend.target
    width = int(backend.num_qubits)

    if target_qubits < 2 or target_qubits > width:
        raise ValueError("Invalid target qubit count.")

    if top_k < 1:
        raise ValueError("top_k must be positive.")

    operation_names = set(target.operation_names)

    required = {"cz", "rzz", "rx"}
    missing = required - operation_names

    if missing:
        raise RuntimeError(
            f"Heron fractional target required: {sorted(missing)}"
        )

    two_qubit_gate = next(
        (name for name in TWO_QUBIT_PRIORITY
         if name in operation_names),
        None
    )

    if two_qubit_gate is None:
        raise RuntimeError("No supported two-qubit gate found.")

    nodes = {}

    for qubit in range(width):
        readout = _metric(
            _properties(target, "measure", (qubit,)), "error"
        )

        single_errors = []
        single_durations = []

        for gate in SINGLE_QUBIT_GATES:
            if gate not in operation_names:
                continue

            prop = _properties(target, gate, (qubit,))
            if prop is None:
                continue

            error = _metric(prop, "error")
            duration = _metric(prop, "duration")

            if error is not None:
                single_errors.append(error)
            if duration is not None:
                single_durations.append(duration)

        nodes[qubit] = {
            "readout_error": readout,
            "rx_error": _metric(
                _properties(target, "rx", (qubit,)), "error"
            ),
            "rx_duration_s": _metric(
                _properties(target, "rx", (qubit,)), "duration"
            ),
            "single_gate_error": _average(single_errors, 1.0),
            "single_gate_duration_s": _average(
                single_durations, 0.0
            )
        }

    edges = {}

    for qargs, prop in target[two_qubit_gate].items():
        if qargs is None or len(qargs) != 2 or prop is None:
            continue

        pair = tuple(sorted(int(q) for q in qargs))
        error = _metric(prop, "error")
        duration = _metric(prop, "duration")

        if error is None:
            continue

        rzz_prop = _properties(target, "rzz", qargs)

        if rzz_prop is None:
            rzz_prop = _properties(
                target, "rzz", tuple(reversed(qargs))
            )

        rzz_error = _metric(rzz_prop, "error")
        rzz_duration = _metric(rzz_prop, "duration")

        errors = [error]
        if rzz_error is not None:
            errors.append(rzz_error)

        gate_durations = [
            value for value in (duration, rzz_duration)
            if value is not None
        ]

        edges[pair] = {
            "gate_error": _average(errors, 1.0),
            "duration_s": (
                _average(gate_durations, 0.0)
                if gate_durations else None
            ),
            "cz_error": error,
            "cz_duration_s": duration,
            "rzz_error": rzz_error,
            "rzz_duration_s": rzz_duration,
            "rzz_calibration_available": (
                rzz_error is not None
                and rzz_duration is not None
            ),
        }

    if not edges:
        raise RuntimeError("No usable calibrated two-qubit edges.")

    adjacency = {q: set() for q in nodes}

    for a, b in edges:
        adjacency[a].add(b)
        adjacency[b].add(a)

    durations = [
        item["duration_s"]
        for item in edges.values()
        if item["duration_s"] is not None
    ]

    duration_reference = (
        statistics.median(durations) if durations else 1.0
    )

    def node_cost(q):
        item = nodes[q]
        readout = (
            item["readout_error"]
            if item["readout_error"] is not None else 1.0
        )
        return 0.5 * readout + 0.5 * item["single_gate_error"]

    def edge_cost(pair):
        item = edges[pair]
        duration = item["duration_s"]
        duration_score = (
            duration / duration_reference
            if duration is not None and duration_reference > 0
            else 1.0
        )
        return 0.7 * item["gate_error"] + 0.3 * duration_score

    ranked = []
    seen = set()

    # Greedy connected-region search from every possible starting qubit.
    for seed in nodes:
        selected = {seed}

        while len(selected) < target_qubits:
            options = []

            for current in selected:
                for candidate in adjacency[current] - selected:
                    pair = tuple(sorted((current, candidate)))
                    options.append((edge_cost(pair), node_cost(candidate),
                                    candidate))

            if not options:
                break

            _, _, chosen = min(options)
            selected.add(chosen)

        if len(selected) != target_qubits:
            continue

        key = tuple(sorted(selected))
        if key in seen:
            continue
        seen.add(key)

        internal_edges = {
            pair: item for pair, item in edges.items()
            if pair[0] in selected and pair[1] in selected
        }

        if not internal_edges:
            continue

        readout_values = [
            nodes[q]["readout_error"]
            for q in selected
            if nodes[q]["readout_error"] is not None
        ]

        single_values = [
            nodes[q]["single_gate_error"] for q in selected
        ]

        gate_errors = [
            item["gate_error"]
            for item in internal_edges.values()
        ]

        gate_durations = [
            item["duration_s"]
            for item in internal_edges.values()
            if item["duration_s"] is not None
        ]

        mean_readout = _average(readout_values, 1.0)
        mean_single = _average(single_values, 1.0)
        mean_two_qubit = _average(gate_errors, 1.0)
        mean_duration = _average(
            gate_durations, duration_reference
        )

        duration_score = (
            mean_duration / duration_reference
            if duration_reference > 0 else 1.0
        )

        score = (
            0.20 * mean_readout
            + 0.20 * mean_single
            + 0.40 * mean_two_qubit
            + 0.20 * duration_score
        )

        ranked.append({
            "score": score,
            "physical_qubits": list(key),
            "physical_edges": [
                {
                    "qubits": list(pair),
                    **item
                }
                for pair, item in sorted(internal_edges.items())
            ],
            "metrics": {
                "mean_readout_error": mean_readout,
                "mean_single_gate_error": mean_single,
                "mean_two_qubit_error": mean_two_qubit,
                "mean_two_qubit_duration_s": mean_duration,
                "calibrated_internal_edges": len(internal_edges),
                "rzz_error_coverage": sum(
                    item["rzz_error"] is not None
                    for item in internal_edges.values()
                ) / len(internal_edges),
                "rzz_duration_coverage": sum(
                    item["rzz_duration_s"] is not None
                    for item in internal_edges.values()
                ) / len(internal_edges),
                "rx_error_coverage": sum(
                    nodes[q]["rx_error"] is not None
                    for q in selected
                ) / len(selected),
                "rx_duration_coverage": sum(
                    nodes[q]["rx_duration_s"] is not None
                    for q in selected
                ) / len(selected)
            }
        })

    if not ranked:
        raise RuntimeError(
            "Unable to find a connected region of requested size."
        )

    ranked.sort(key=lambda item: item["score"])

    return {
        "schema": "QSMARTSELECT-HW-001",
        "created_utc": datetime.now(timezone.utc).isoformat(),
        "backend": str(backend.name),
        "source": "backend.target",
        "calibration_is_live": (
            not str(backend.name).lower().startswith("fake")
        ),
        "two_qubit_gate": two_qubit_gate,
        "native_entangling_gates": ["cz", "rzz"],
        "fractional_gates_required": True,
        "optimization_level": 3,
        "scoring_policy": "available_calibration_equal_gate_weight",
        "missing_fractional_calibration": "reported_not_imputed",
        "target_qubits": target_qubits,
        "objective": "independent_hardware_quality",
        "selected_configuration": ranked[0],
        "candidate_configurations": ranked[:top_k],
        "hardware_jobs_submitted": 0
    }


def save_hardware_profile(profile, output_directory):
    output = Path(output_directory)
    output.mkdir(parents=True, exist_ok=True)

    report = output / "hardware_profile.json"
    digest_file = output / "hardware_profile.json.sha256"

    payload = json.dumps(
        profile, indent=2, sort_keys=True
    ).encode("utf-8")

    digest = __import__("hashlib").sha256(payload).hexdigest()

    report.write_bytes(payload)
    digest_file.write_text(
        digest + "  hardware_profile.json\n",
        encoding="utf-8"
    )

    return report, digest_file, digest
