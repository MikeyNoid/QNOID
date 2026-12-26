import sys
import json
import time
import hashlib
from pathlib import Path
from collections import Counter

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from qiskit.transpiler.preset_passmanagers import (
    generate_preset_pass_manager
)

from core.reference_circuit import build_mod17_reference
from backends.fake_backends import load_fake_backends

OUTPUT = ROOT / "experiments" / "experiment_001_mod17_layout"
OUTPUT.mkdir(parents=True, exist_ok=False)

circuit = build_mod17_reference()

source_hash = hashlib.sha256(
    (ROOT / "core" / "reference_circuit.py").read_bytes()
).hexdigest()

strategies = [
    ("default", None, None),
    ("sabre", "sabre", "sabre"),
    ("dense", "dense", "sabre"),
    ("trivial", "trivial", "sabre"),
]

backends = load_fake_backends()
results = []

print("EXPERIMENT: QS-SCO-002")
print("SOURCE: QS002 MOD17 REFERENCE")
print("LOGICAL QUBITS:", circuit.num_qubits)
print("SOURCE SHA256:", source_hash)
print("OPTIMISATION LEVEL: 2")
print("TRANSPILE SEED: 7")

for backend_name, backend in backends.items():

    print("\n" + "="*55)
    print("BACKEND:", backend_name)
    print("PHYSICAL QUBITS:", backend.num_qubits)

    for strategy, layout, routing in strategies:

        print("\nRUNNING:", strategy, flush=True)

        options = {
            "backend": backend,
            "optimization_level": 2,
            "seed_transpiler": 7,
        }

        if layout is not None:
            options["layout_method"] = layout

        if routing is not None:
            options["routing_method"] = routing

        start = time.perf_counter()

        manager = generate_preset_pass_manager(**options)
        compiled = manager.run(circuit)

        elapsed = time.perf_counter() - start

        operations = compiled.count_ops()

        two_qubit = [
            item for item in compiled.data
            if len(item.qubits) == 2
        ]

        two_qubit_breakdown = Counter(
            item.operation.name for item in two_qubit
        )

        physical_used = sorted({
            compiled.find_bit(qubit).index
            for item in two_qubit
            for qubit in item.qubits
        })

        metrics = {
            "backend": backend_name,
            "strategy": strategy,
            "layout_method": layout or "backend_default",
            "routing_method": routing or "backend_default",
            "logical_qubits": circuit.num_qubits,
            "transpiled_qubits": compiled.num_qubits,
            "physical_qubits_used": len(physical_used),
            "physical_qubit_indices": physical_used,
            "total_gates": compiled.size(),
            "depth": compiled.depth(),
            "two_qubit_gates": len(two_qubit),
            "two_qubit_breakdown": dict(two_qubit_breakdown),
            "cx_gates": operations.get("cx", 0),
            "cz_gates": operations.get("cz", 0),
            "ecr_gates": operations.get("ecr", 0),
            "swap_gates": operations.get("swap", 0),
            "compile_seconds": round(elapsed, 4),
        }

        results.append(metrics)

        print("TOTAL GATES:", metrics["total_gates"])
        print("DEPTH:", metrics["depth"])
        print("TWO-QUBIT GATES:", metrics["two_qubit_gates"])
        print("TWO-QUBIT BREAKDOWN:", metrics["two_qubit_breakdown"])
        print("SWAPS:", metrics["swap_gates"])
        print("PHYSICAL QUBITS USED:", metrics["physical_qubits_used"])
        print("COMPILE SECONDS:", metrics["compile_seconds"])

payload = {
    "experiment": "QS-SCO-002",
    "version": "0.1.0",
    "circuit": "QS002 EXP006L3 MOD17",
    "source_sha256": source_hash,
    "optimization_level": 2,
    "transpiler_seed": 7,
    "hardware_jobs_submitted": 0,
    "results": results,
}

result_path = OUTPUT / "results.json"
result_path.write_text(
    json.dumps(payload, indent=2),
    encoding="utf-8"
)

print("\n" + "="*55)
print("EXPERIMENT:", payload["experiment"])
print("COMPILED CANDIDATES:", len(results))
print("RESULTS SAVED:", result_path)
print("BACKENDS TESTED:", len(backends))
print("IBM JOBS SUBMITTED: 0")
print("OVERALL: PASS")
