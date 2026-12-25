
from qiskit import QuantumCircuit
from ..oracles.lookup_oracle import build_lookup_oracle
from .qft import inverse_qft

def build_ecdlp_circuit(curve, max_lookup_bits=4):
    oracle, metadata = build_lookup_oracle(
        curve, max_lookup_bits
    )

    width = metadata["input_width"]
    input_bits = 2*width

    circuit = QuantumCircuit(metadata["total_qubits"])

    for qubit in range(input_bits):
        circuit.h(qubit)

    circuit.compose(oracle, inplace=True)

    inverse_qft(circuit, range(width))
    inverse_qft(circuit, range(width, input_bits))

    metadata["gate_count"] = int(sum(circuit.count_ops().values()))
    metadata["depth"] = int(circuit.depth())
    metadata["gate_breakdown"] = {
        str(k): int(v) for k, v in circuit.count_ops().items()
    }

    return circuit, metadata
