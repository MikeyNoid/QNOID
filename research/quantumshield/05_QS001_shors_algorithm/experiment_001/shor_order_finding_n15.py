import sys
import json
import math
import numpy as np
from pathlib import Path
from collections import Counter
from fractions import Fraction

import qiskit
from qiskit import QuantumCircuit
from qiskit.circuit.library import UnitaryGate
from qiskit.quantum_info import Statevector

N = 15
A = 2
COUNT_QUBITS = 4
WORK_QUBITS = 4
SHOTS = 4096
SEED = 2026

def modular_multiplication(multiplier):
    matrix = np.zeros((16, 16), dtype=complex)

    for x in range(16):
        y = (multiplier * x) % 15 if x < 15 else 15
        matrix[y, x] = 1

    return matrix

def inverse_qft(circuit, qubits):
    n = len(qubits)

    for i in range(n // 2):
        circuit.swap(qubits[i], qubits[n - i - 1])

    for j in reversed(range(n)):
        for k in reversed(range(j + 1, n)):
            circuit.cp(
                -np.pi / (2 ** (k - j)),
                qubits[k],
                qubits[j]
            )
        circuit.h(qubits[j])

circuit = QuantumCircuit(COUNT_QUBITS + WORK_QUBITS)

count = list(range(COUNT_QUBITS))
work = list(range(COUNT_QUBITS, COUNT_QUBITS + WORK_QUBITS))

# Initialise the modular exponentiation register to |1>.
circuit.x(work[0])

# Prepare the phase-estimation register.
for q in count:
    circuit.h(q)

# Apply controlled modular multiplication by a^(2^j) mod N.
for j in range(COUNT_QUBITS):
    multiplier = pow(A, 2 ** j, N)

    if multiplier != 1:
        gate = UnitaryGate(
            modular_multiplication(multiplier),
            label=f"Mul{multiplier}"
        ).control(1)

        circuit.append(gate, [count[j]] + work)

# Recover the phase information.
inverse_qft(circuit, count)

# Run ideal statevector simulation.
state = Statevector.from_instruction(circuit)
full_probabilities = state.probabilities()

# Marginalise over the four work qubits.
phase_probabilities = []

for value in range(2 ** COUNT_QUBITS):
    probability = sum(
        full_probabilities[value + (work_value << COUNT_QUBITS)]
        for work_value in range(2 ** WORK_QUBITS)
    )
    phase_probabilities.append(float(probability))

phase_probabilities = np.array(phase_probabilities)
phase_probabilities /= phase_probabilities.sum()

# Reproducible simulated measurements.
rng = np.random.default_rng(SEED)

samples = rng.choice(
    2 ** COUNT_QUBITS,
    size=SHOTS,
    p=phase_probabilities
)

counts = Counter(int(x) for x in samples)

# Recover candidate orders and factors.
recovered_factors = set()
candidate_orders = []

for measured, frequency in counts.most_common():
    phase = Fraction(measured, 2 ** COUNT_QUBITS).limit_denominator(N)

    if phase.numerator == 0:
        continue

    order = phase.denominator

    if pow(A, order, N) == 1:
        candidate_orders.append(order)

        if order % 2 == 0:
            x = pow(A, order // 2, N)

            if x not in (1, N - 1):
                f1 = math.gcd(x - 1, N)
                f2 = math.gcd(x + 1, N)

                if f1 not in (1, N):
                    recovered_factors.add(f1)

                if f2 not in (1, N):
                    recovered_factors.add(f2)

factors = sorted(recovered_factors)

output = {
    "experiment": "QS-001-EXP001",
    "algorithm": "Shor order-finding",
    "modulus": N,
    "base": A,
    "counting_qubits": COUNT_QUBITS,
    "work_qubits": WORK_QUBITS,
    "shots": SHOTS,
    "seed": SEED,
    "backend": "Qiskit Statevector simulator",
    "qiskit_version": qiskit.__version__,
    "phase_counts": {
        str(k): int(v) for k, v in sorted(counts.items())
    },
    "candidate_orders": sorted(set(candidate_orders)),
    "recovered_factors": factors,
    "factorisation_success": factors == [3, 5],
    "hardware_execution": False,
    "limitations": [
        "Ideal noiseless simulation",
        "Reduced mathematical example N=15",
        "Not a demonstration of breaking production signatures"
    ]
}

Path(sys.argv[1]).write_text(
    json.dumps(output, indent=2),
    encoding="utf-8"
)

print("QNOID QUANTUMSHIELD QS-001")
print("EXPERIMENT: 001")
print("ALGORITHM: Shor order-finding")
print(f"QISKIT VERSION: {qiskit.__version__}")
print(f"SIMULATED SHOTS: {SHOTS}")
print(f"TOP PHASES: {counts.most_common(4)}")
print(f"CANDIDATE ORDERS: {sorted(set(candidate_orders))}")
print(f"RECOVERED FACTORS: {factors}")
print(f"FACTORISATION: {'PASS' if factors == [3, 5] else 'FAIL'}")
print("HARDWARE EXECUTION: FALSE")
