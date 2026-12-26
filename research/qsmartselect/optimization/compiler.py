from qiskit.transpiler.preset_passmanagers import (
    generate_preset_pass_manager,
)


def compile_candidate(
    circuit,
    backend,
    layout_method=None,
    routing_method=None,
    seed=7,
    initial_layout=None,
):
    required = {"cz", "rzz", "rx"}
    available = set(backend.target.operation_names)
    missing = required - available

    if missing:
        raise ValueError(
            f"Heron fractional target required. Missing: {sorted(missing)}"
        )

    options = {
        "backend": backend,
        "optimization_level": 3,
        "seed_transpiler": seed,
    }

    if layout_method is not None:
        options["layout_method"] = layout_method

    if routing_method is not None:
        options["routing_method"] = routing_method

    if initial_layout is not None:
        if len(initial_layout) < circuit.num_qubits:
            raise ValueError("Hardware profile has insufficient physical qubits.")

        if len(set(initial_layout)) != len(initial_layout):
            raise ValueError("Initial physical layout contains duplicate qubits.")

        options["initial_layout"] = list(initial_layout)

    manager = generate_preset_pass_manager(**options)
    return manager.run(circuit)


def circuit_metrics(compiled):
    operations = compiled.count_ops()

    two_qubit = [
        item for item in compiled.data
        if len(item.qubits) == 2
        and item.operation.name != "barrier"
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
        "rzz_gates": operations.get("rzz", 0),
        "rx_gates": operations.get("rx", 0),
        "total_entangling_gates": (
            operations.get("cz", 0)
            + operations.get("rzz", 0)
        ),
        "swap_gates": operations.get("swap", 0),
        "physical_qubits_used": len(physical_qubits),
        "gate_breakdown": {
            str(name): int(count)
            for name, count in operations.items()
        },
    }
