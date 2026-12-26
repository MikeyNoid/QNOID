import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

import numpy as np
from qiskit.quantum_info import Statevector
from core.reference_circuit import build_mod17_reference

def validate_reference():
    n = 6
    p = 17
    total = 18

    circuit = build_mod17_reference()

    initial = np.zeros(1 << total, dtype=complex)
    expected = np.zeros_like(initial)
    amplitude = 1 / np.sqrt(p*p)

    for a in range(p):
        for b in range(p):
            initial[a + (b << n)] = amplitude
            expected[a + (((a+b) % p) << n)] = amplitude

    initial_state = Statevector(initial)
    result = initial_state.evolve(circuit)

    error = float(np.max(np.abs(result.data-expected)))
    fidelity = float(abs(np.vdot(expected,result.data))**2)

    recovered = result.evolve(circuit.inverse())
    inverse_error = float(
        np.max(np.abs(recovered.data-initial))
    )

    assert error < 1e-9, error
    assert fidelity > 1-1e-9, fidelity
    assert inverse_error < 1e-9, inverse_error

    return error, fidelity, inverse_error

error, fidelity, inverse_error = validate_reference()

print("REFERENCE VALIDATION: PASS")
print("INPUT PAIRS:", 289)
print("LOGICAL QUBITS:", 18)
print("MAXIMUM ERROR:", error)
print("FIDELITY:", fidelity)
print("INVERSE ERROR:", inverse_error)
