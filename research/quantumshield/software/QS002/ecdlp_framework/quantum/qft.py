
import numpy as np

def inverse_qft(circuit, qubits):
    qubits = list(qubits)
    n = len(qubits)

    for i in range(n//2):
        circuit.swap(qubits[i], qubits[n-1-i])

    for j in reversed(range(n)):
        for k in reversed(range(j+1, n)):
            circuit.cp(
                -np.pi/(2**(k-j)),
                qubits[k],
                qubits[j]
            )
        circuit.h(qubits[j])

    return circuit
