from qiskit import QuantumCircuit

from qsmartselect.integration.hardware_handover import (
    recommend_hardware,
    load_verified_handover,
)


def workload_requirements(circuit):
    if not isinstance(circuit, QuantumCircuit):
        raise TypeError("QuantumShield must supply a QuantumCircuit.")

    if circuit.num_qubits < 2:
        raise ValueError("At least two logical qubits required.")

    return {
        "circuit_name": circuit.name,
        "required_qubits": circuit.num_qubits,
        "classical_bits": circuit.num_clbits,
        "logical_depth": circuit.depth(),
        "logical_gate_count": circuit.size(),
    }


def request_hardware(circuit, backend, top_k=10):
    requirements = workload_requirements(circuit)

    handover = recommend_hardware(
        backend=backend,
        required_qubits=requirements["required_qubits"],
        top_k=top_k,
    )

    handover["quantumshield_workload"] = requirements

    return handover


def request_preserved_hardware(
    circuit, profile_path, expected_sha256
):
    requirements = workload_requirements(circuit)

    handover = load_verified_handover(
        profile_path,
        expected_sha256,
        required_qubits=requirements["required_qubits"],
    )

    handover["quantumshield_workload"] = requirements

    return handover
