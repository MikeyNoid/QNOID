import hashlib
import json
from pathlib import Path

from ..hardware.independent_optimizer import (
    select_hardware_profile,
)


def build_handover(profile, required_qubits):
    if profile.get("schema") != "QSMARTSELECT-HW-001":
        raise ValueError("Invalid QSmartSelect hardware profile.")

    if profile.get("optimization_level") != 3:
        raise ValueError("Optimisation level 3 required.")

    if profile.get("fractional_gates_required") is not True:
        raise ValueError("Fractional target required.")

    selected = profile["selected_configuration"]
    physical_qubits = selected["physical_qubits"]

    if len(physical_qubits) != required_qubits:
        raise ValueError("Hardware and workload widths differ.")

    if len(set(physical_qubits)) != required_qubits:
        raise ValueError("Duplicate physical qubits.")

    metrics = selected["metrics"]

    return {
        "schema": "QSMARTSELECT-QS-HANDOVER-001",
        "producer": "QSmartSelect",
        "consumer": "QuantumShield",
        "backend": profile["backend"],
        "required_qubits": required_qubits,
        "recommended_physical_qubits": physical_qubits,
        "physical_edges": selected["physical_edges"],
        "hardware_score": selected["score"],
        "calibration_metrics": metrics,
        "profile_created_utc": profile["created_utc"],
        "use_fractional_gates": True,
        "optimization_level": 3,
        "seed_transpiler": 7,
        "workload_specific": False,
        "hardware_jobs_submitted": 0,
    }


def recommend_hardware(backend, required_qubits, top_k=10):
    profile = select_hardware_profile(
        backend=backend,
        target_qubits=required_qubits,
        top_k=top_k,
    )

    return build_handover(profile, required_qubits)


def load_verified_handover(profile_path, expected_sha256,
                           required_qubits):
    payload = Path(profile_path).read_bytes()

    actual = hashlib.sha256(payload).hexdigest()

    if actual.lower() != expected_sha256.lower():
        raise ValueError("Hardware profile fingerprint mismatch.")

    profile = json.loads(payload)

    handover = build_handover(profile, required_qubits)

    handover["source_profile_sha256"] = actual

    return handover
