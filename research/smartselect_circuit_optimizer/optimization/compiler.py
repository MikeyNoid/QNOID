from qiskit.transpiler.preset_passmanagers import (
    generate_preset_pass_manager,
)


def compile_candidate(
    circuit,
    backend,
    layout_method=None,
    routing_method=None,
    seed=7,
):
    options = {
        "backend": backend,
        "optimization_level": 2,
        "seed_transpiler": seed,
    }

    if layout_method is not None:
        options["layout_method"] = layout_method

    if routing_method is not None:
        options["routing_method"] = routing_method

    manager = generate_preset_pass_manager(**options)
    return manager.run(circuit)


def circuit_metrics(compiled):
    operations = compiled.count_ops()

    two_qubit = [
        item for item in compiled.data
        if len(item.qubits) == 2
    ]

    physical_qubits = {
        compiled.find_bit(q).index
        for item in two_qubit
        for q in item.qubits
    }

    return {
        "total_gates": compiled.size(),
        "depth": compiled.depth(),
        "two_qubit_gates": len(two_qubit),
        "cx_gates": operations.get("cx", 0),
        "cz_gates": operations.get("cz", 0),
        "swap_gates": operations.get("swap", 0),
        "physical_qubits_used": len(physical_qubits),
        "gate_breakdown": {
            str(name): int(count)
            for name, count in operations.items()
        },
    }
