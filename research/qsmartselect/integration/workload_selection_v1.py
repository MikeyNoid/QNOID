"""QSmartSelect workload-specific ranking using the preserved Heron compiler."""
import copy
import math
from collections import Counter
from .hardware_handover import build_handover
from .compilation_handover import compile_workload
from ..hardware.independent_optimizer import select_hardware_profile


def metric(prop, key):
    value = getattr(prop, key, None)
    if value is None:
        return None
    value = float(value)
    if not math.isfinite(value) or value < 0 or (key == "error" and value > 1):
        return None
    return value


def calibration_snapshot(backend):
    """Native operation properties as observed, without filling missing values."""
    rows = []
    for name in sorted(backend.target.operation_names):
        for qargs, prop in backend.target[name].items():
            rows.append({"gate": name, "qargs": None if qargs is None else list(qargs),
                         "error": metric(prop, "error"), "duration_s": metric(prop, "duration")})
    return {"backend": str(backend.name), "num_qubits": int(backend.num_qubits),
            "operations": rows}


def score_compiled(compiled, backend):
    usage = Counter()
    for item in compiled.data:
        name = item.operation.name
        if name == "barrier":
            continue
        qargs = tuple(compiled.find_bit(q).index for q in item.qubits)
        if len(qargs) == 2 and name not in {"cz", "rzz"}:
            raise ValueError("Non-Heron entangling instruction: " + name)
        usage[name, qargs] += 1
    known_error = known_duration = 0.0
    missing_error = missing_ent_error = missing_duration = entanglers = 0
    details = []
    for (name, qargs), count in sorted(usage.items()):
        props = backend.target[name].get(qargs)
        err, duration = metric(props, "error"), metric(props, "duration")
        is_entangler = name in {"cz", "rzz"}
        if is_entangler:
            entanglers += count
        # RZ is the virtual phase operation in this Heron workflow. It
        # is listed but not charged in the calibrated-error proxy.
        if name != "rz":
            if err is None:
                missing_error += count
                if is_entangler:
                    missing_ent_error += count
            else:
                known_error += err * count
            if duration is None:
                missing_duration += count
            else:
                known_duration += duration * count
        details.append({"gate": name, "physical_qubits": list(qargs), "uses": count,
                        "error": err, "duration_s": duration,
                        "included_in_proxy": name != "rz"})
    complete = missing_error == 0
    # Complete error coverage takes priority. For partial coverage, fewer
    # unknown operations takes priority; never treat unknown as zero.
    key = (not complete, missing_ent_error, missing_error, known_error,
           entanglers, int(compiled.depth()), int(compiled.size()))
    return {"rank_key": list(key), "complete_error_coverage": complete,
            "missing_entangling_error_occurrences": missing_ent_error,
            "missing_error_occurrences": missing_error,
            "missing_duration_occurrences": missing_duration,
            "known_error_sum_proxy": known_error,
            "known_duration_sum_s_not_scheduled": known_duration,
            "native_entanglers": entanglers, "depth": int(compiled.depth()),
            "gate_count": int(compiled.size()), "physical_gate_usage": details}


def rank_workload(circuit, backend, workload_requirements, top_k=3):
    """Reuse hardware selection/build_handover/compile_workload, rank actual usage."""
    from qiskit.exceptions import QiskitError
    profile = select_hardware_profile(backend, target_qubits=circuit.num_qubits, top_k=top_k)
    candidates, rejected = [], []
    for index, config in enumerate(profile["candidate_configurations"]):
        ids = list(config["physical_qubits"])
        for order, layout in (("forward", ids), ("reverse", list(reversed(ids)))):
            label = f"region_{index + 1}_{order}"
            selected = copy.deepcopy(config)
            selected["physical_qubits"] = layout
            selected_profile = {**profile, "selected_configuration": selected}
            h = build_handover(selected_profile, circuit.num_qubits)
            h["quantumshield_workload"] = workload_requirements
            try:
                compiled, c = compile_workload(circuit, backend, h)
                if not c["within_recommended_region"]:
                    rejected.append({"candidate": label, "reason": "routing outside region",
                                     "outside": c["outside_recommended_region"]})
                    continue
                score = score_compiled(compiled, backend)
                candidates.append({"candidate": label, "handover": h,
                                   "compilation": c, "score": score, "circuit": compiled})
            except (ValueError, RuntimeError, QiskitError) as exc:
                rejected.append({"candidate": label, "reason": str(exc)})
    candidates.sort(key=lambda item: (item["score"]["rank_key"], item["candidate"]))
    return profile, candidates, rejected
