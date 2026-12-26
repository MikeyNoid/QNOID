import json
from pathlib import Path

from qiskit import QuantumCircuit
from qiskit.transpiler import InstructionDurations, PassManager
from qiskit.transpiler.passes import ALAPScheduleAnalysis
import qiskit.synthesis.multi_controlled as mcx

from ..backends.fake_backends import load_fake_backends
from ..optimization.compiler import compile_candidate, circuit_metrics

ROOT = Path(__file__).resolve().parents[1]
CALIBRATION_FILE = (
    ROOT / "experiments" / "experiment_002_calibration"
    / "calibration_results.json"
)

MCX_METHODS = (
    "synth_mcx_gray_code",
    "synth_mcx_noaux_sp22",
    "synth_mcx_1_dirty_kg24",
    "synth_mcx_2_dirty_kg24",
    "synth_mcx_n_dirty_i15",
    "synth_mcx_n_dirty_m15",
)


def _load_calibration(backend_name):
    data = json.loads(CALIBRATION_FILE.read_text(encoding="utf-8"))

    for backend in data["results"]:
        if backend["backend"] != backend_name:
            continue

        return {
            tuple(sorted(record["qubits"])):
                float(record["gate_error"])
            for record in backend["gate_calibrations"]
            if record["gate"] == "cz"
        }

    raise KeyError(f"No calibration snapshot for {backend_name}")


def _replace_mcx(circuit, method_name):
    from qiskit import QuantumRegister

    synthesizer = getattr(mcx, method_name)
    replacements = {}

    for index, item in enumerate(circuit.data):
        if item.operation.name != "mcx":
            continue

        controls = len(item.qubits) - 1

        if item.operation.ctrl_state != (1 << controls) - 1:
            raise ValueError("Unsupported open-control MCX.")

        replacement = synthesizer(controls)
        required = replacement.num_qubits - len(item.qubits)

        if required < 0:
            raise ValueError("Invalid synthesis width.")

        replacements[index] = (replacement, required)

    if not replacements:
        raise ValueError("No MCX gates found in QuantumShield workload.")

    workspace_size = max(
        required for _, required in replacements.values()
    )

    result = circuit.copy_empty_like()
    result.name = f"{circuit.name}_{method_name}"
    result.global_phase = circuit.global_phase

    workspace = []

    if workspace_size:
        register = QuantumRegister(
            workspace_size, "smartselect_workspace"
        )
        result.add_register(register)
        workspace = list(register)

    for index, item in enumerate(circuit.data):
        qargs = [
            result.qubits[circuit.find_bit(q).index]
            for q in item.qubits
        ]
        cargs = [
            result.clbits[circuit.find_bit(c).index]
            for c in item.clbits
        ]

        if index in replacements:
            replacement, required = replacements[index]
            result.append(
                replacement.to_gate(label=method_name),
                qargs + workspace[:required]
            )
        else:
            result.append(item.operation, qargs, cargs)

    result.metadata = dict(circuit.metadata or {})
    result.metadata["smartselect_workspace_qubits"] = workspace_size

    return result



def _scheduled_duration(compiled, durations, backend):
    """Return ALAP scheduled duration in backend dt and microseconds."""
    manager = PassManager([
        ALAPScheduleAnalysis(durations)
    ])
    manager.run(compiled)

    starts = manager.property_set.get("node_start_time")

    if starts is None:
        raise RuntimeError("ALAP scheduling produced no start times.")

    finish_times = []

    for node, start in starts.items():
        qargs = [
            compiled.find_bit(q).index
            for q in node.qargs
        ]

        duration = durations.get(
            node.op.name, qargs, unit="dt"
        )

        if duration is None:
            raise RuntimeError(
                f"Missing duration for {node.op.name} on {qargs}"
            )

        finish_times.append(start + duration)

    duration_dt = max(finish_times, default=0)

    return {
        "scheduled_duration_dt": duration_dt,
        "scheduled_duration_us": duration_dt * backend.dt * 1e6,
    }


def select_candidates(
    candidates, backend_name="FakeFez", *, return_compiled=False,
    duration_aware=False, hardware_profile=None
):
    if not candidates:
        raise ValueError("No candidate circuits supplied.")

    if isinstance(backend_name, str):
        backends = load_fake_backends()

        if backend_name not in backends:
            raise ValueError(f"Unsupported backend: {backend_name}")

        backend = backends[backend_name]
        calibration = _load_calibration(backend_name)
        calibration_source = str(CALIBRATION_FILE)
        calibration_is_live = False

    else:
        from qiskit_ibm_runtime import IBMBackend
        from datetime import datetime, timezone
        import math

        backend = backend_name

        if not isinstance(backend, IBMBackend):
            raise TypeError("Expected an authenticated IBMBackend.")

        backend_name = backend.name

        if "cz" not in backend.target.operation_names:
            raise ValueError("Backend does not expose CZ instructions.")

        calibration = {}

        for pair, properties in backend.target["cz"].items():
            if pair is None or properties is None:
                continue

            error = properties.error

            if error is None:
                continue

            error = float(error)

            if not math.isfinite(error) or not 0 <= error <= 1:
                raise ValueError(f"Invalid CZ error for {pair}")

            calibration[tuple(sorted(pair))] = error

        if not calibration:
            raise RuntimeError("No usable backend CZ calibration.")

        calibration_source = (
            f"IBMBackend.target:{backend_name}:"
            f"{datetime.now(timezone.utc).isoformat()}"
        )
        calibration_is_live = True
    durations = None

    if duration_aware:
        if not calibration_is_live:
            raise ValueError(
                "Duration-aware selection requires a live IBM backend."
            )
        durations = InstructionDurations.from_backend(backend)

    initial_layout = None
    profile_qubits = []

    if hardware_profile is not None:
        if hardware_profile.get("schema") != "SMARTSELECT-HW-001":
            raise ValueError("Unsupported SmartSelect hardware profile.")

        selected = hardware_profile.get("selected_configuration", {})
        profile_qubits = [
            int(q) for q in selected.get("physical_qubits", [])
        ]

        if not profile_qubits:
            raise ValueError("Hardware profile has no selected physical qubits.")

        if len(set(profile_qubits)) != len(profile_qubits):
            raise ValueError("Hardware profile contains duplicate physical qubits.")

        maximum_width = max(
            circuit.num_qubits for circuit in candidates.values()
        )

        if len(profile_qubits) < maximum_width:
            raise ValueError(
                "Hardware profile is narrower than the widest candidate."
            )

    records = {}

    for name, circuit in candidates.items():
        candidate_layout = None

        if hardware_profile is not None:
            candidate_layout = profile_qubits[:circuit.num_qubits]

            if len(candidate_layout) != circuit.num_qubits:
                raise ValueError(
                    f"Invalid initial layout for candidate {name}."
                )

        compiled = compile_candidate(
            circuit,
            backend,
            initial_layout=candidate_layout
        )
        metrics = circuit_metrics(compiled)

        duration_metrics = {}
        if duration_aware:
            duration_metrics = _scheduled_duration(
                compiled, durations, backend
            )

        edge_usage = {}
        missing = []

        for item in compiled.data:
            if item.operation.name != "cz":
                continue

            pair = tuple(sorted(
                compiled.find_bit(q).index
                for q in item.qubits
            ))

            edge_usage[pair] = edge_usage.get(pair, 0) + 1

        weighted_error = 0.0

        for pair, occurrences in edge_usage.items():
            if pair not in calibration:
                missing.append(pair)
            else:
                weighted_error += (
                    calibration[pair] * occurrences
                )

        if missing:
            raise RuntimeError(
                f"Missing physical calibration edges: {missing[:10]}"
            )

        records[name] = {
            "circuit": circuit,
            "metrics": metrics,
            "weighted_cz_error": weighted_error,
            "physical_edges": [
                {
                    "qubits": list(pair),
                    "uses": count,
                    "gate_error": calibration[pair]
                }
                for pair, count in sorted(edge_usage.items())
            ],
            "compiled": compiled,
            "initial_layout_requested": candidate_layout,
            **duration_metrics,
        }

    keys = (
        "total_gates",
        "depth",
        "two_qubit_gates",
        "weighted_cz_error",
    )

    if duration_aware:
        keys += ("scheduled_duration_dt",)

    minima = {
        key: max(
            min(
                record["metrics"][key]
                if key in record["metrics"]
                else record[key]
                for record in records.values()
            ),
            1e-12
        )
        for key in keys
    }

    ranking = []

    for name, record in records.items():
        values = {
            **record["metrics"],
            "weighted_cz_error": record["weighted_cz_error"],
        }

        if duration_aware:
            values["scheduled_duration_dt"] = (
                record["scheduled_duration_dt"]
            )

        score = sum(
            values[key] / minima[key] / len(keys)
            for key in keys
        )

        ranking.append({
            "implementation": name,
            **record["metrics"],
            "weighted_cz_error": record["weighted_cz_error"],
            **(
                {
                    "scheduled_duration_dt":
                        record["scheduled_duration_dt"],
                    "scheduled_duration_us":
                        record["scheduled_duration_us"],
                }
                if duration_aware else {}
            ),
            "score": round(score, 8),
        })

    ranking.sort(key=lambda item: (
        item["score"],
        item["total_gates"],
        item["depth"],
    ))

    winner = ranking[0]["implementation"]
    selected = records[winner]

    layout = getattr(selected["compiled"], "layout", None)
    initial = getattr(layout, "initial_layout", None) if layout else None

    physical_mapping = {}

    if initial is not None:
        physical_mapping = {
            str(qubit): int(physical)
            for qubit, physical in initial.get_virtual_bits().items()
        }

    logical_mapping = {}

    if layout is not None:
        indices = layout.initial_index_layout(
            filter_ancillas=True
        )
        logical_mapping = {
            str(index): int(physical)
            for index, physical in enumerate(indices)
        }

    recommendation = {
        "logical_input_mapping": logical_mapping,
        "logical_circuit_width": selected["circuit"].num_qubits,
        "compiled_circuit_width": selected["compiled"].num_qubits,
        "workspace_qubits": selected["circuit"].metadata.get(
            "smartselect_workspace_qubits", 0
        ),
        "schema": (
            "QS-SCO-065-v1" if duration_aware else "QS-SCO-032-v1"
        ),
        "selected_implementation": winner,
        "backend": backend_name,
        "objective": (
            "balanced_hardware_aware_duration"
            if duration_aware else "balanced_hardware_aware"
        ),
        "duration_aware": duration_aware,
        "score": ranking[0]["score"],
        "candidate_ranking": ranking,
        "physical_qubit_mapping": physical_mapping,
        "hardware_profile_used": hardware_profile is not None,
        "hardware_profile_schema": (
            hardware_profile.get("schema") if hardware_profile else None
        ),
        "hardware_profile_qubits": profile_qubits,
        "initial_layout_requested": selected["initial_layout_requested"],
        "physical_edges": selected["physical_edges"],
        "calibration_source": calibration_source,
        "calibration_is_live": calibration_is_live,
        "hardware_jobs_submitted": 0,
    }

    if return_compiled:
        return selected["compiled"], recommendation

    return selected["circuit"], recommendation


def recommend_mcx_variants(
    circuit, backend_name="FakeFez", *, return_compiled=False,
    duration_aware=False, hardware_profile=None
):
    candidates = {
        method: _replace_mcx(circuit, method)
        for method in MCX_METHODS
    }

    return select_candidates(
        candidates,
        backend_name,
        return_compiled=return_compiled,
        duration_aware=duration_aware,
        hardware_profile=hardware_profile,
    )
