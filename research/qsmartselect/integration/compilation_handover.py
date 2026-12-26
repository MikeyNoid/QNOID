from qiskit import QuantumCircuit

from ..optimization.compiler import (
    compile_candidate,
    circuit_metrics,
)


def compile_workload(circuit, backend, handover):
    if not isinstance(circuit, QuantumCircuit):
        raise TypeError("Expected a QuantumCircuit.")

    if handover.get("schema") != "QSMARTSELECT-QS-HANDOVER-001":
        raise ValueError("Invalid hardware handover.")

    if str(backend.name) != handover["backend"]:
        raise ValueError("Backend mismatch.")

    if handover["required_qubits"] != circuit.num_qubits:
        raise ValueError("Workload width mismatch.")

    if handover.get("use_fractional_gates") is not True:
        raise ValueError("Fractional gates required.")

    if handover.get("optimization_level") != 3:
        raise ValueError("Optimisation level 3 required.")

    required = {"cz", "rzz", "rx"}

    if not required.issubset(backend.target.operation_names):
        raise ValueError("Backend lacks required Heron gates.")

    layout = list(handover["recommended_physical_qubits"])

    if len(layout) != circuit.num_qubits:
        raise ValueError("Invalid hardware layout width.")

    if len(set(layout)) != len(layout):
        raise ValueError("Duplicate physical qubits.")

    if any(q < 0 or q >= backend.num_qubits for q in layout):
        raise ValueError("Physical qubit outside backend range.")

    compiled = compile_candidate(
        circuit,
        backend,
        seed=handover["seed_transpiler"],
        initial_layout=layout,
    )

    active = set()
    entangling_edges = set()

    for instruction in compiled.data:
        name = instruction.operation.name

        if name == "barrier":
            continue

        qargs = tuple(
            compiled.find_bit(q).index
            for q in instruction.qubits
        )

        active.update(qargs)

        if name in {"cz", "rzz"}:
            entangling_edges.add(tuple(sorted(qargs)))

        if not backend.target.instruction_supported(
            operation_name=name,
            qargs=qargs,
        ):
            raise RuntimeError(
                f"Unsupported instruction: {name} {qargs}"
            )

    outside = active - set(layout)

    metrics = circuit_metrics(compiled)

    return compiled, {
        "schema": "QSMARTSELECT-COMPILATION-001",
        "backend": str(backend.name),
        "logical_qubits": circuit.num_qubits,
        "initial_layout": layout,
        "active_physical_qubits": sorted(active),
        "outside_recommended_region": sorted(outside),
        "within_recommended_region": not outside,
        "entangling_edges": [
            list(pair) for pair in sorted(entangling_edges)
        ],
        "optimization_level": 3,
        "use_fractional_gates": True,
        "metrics": metrics,
        "hardware_jobs_submitted": 0,
    }
