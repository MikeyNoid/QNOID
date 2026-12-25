import sys
import json
import math
import numpy as np
import qiskit

from pathlib import Path
from collections import Counter
from fractions import Fraction
from qiskit import QuantumCircuit
from qiskit.quantum_info import Statevector

N = 15
A = 2
COUNT_QUBITS = 4
WORK_QUBITS = 2
SHOTS = 4096
SEED = 2026

# Work-register encoding:
# 00 represents 1
# 01 represents 2
# 10 represents 4
# 11 represents 8
#
# Multiplication by 2 modulo 15 is incrementing
# this two-bit exponent modulo 4.

def controlled_increment(circuit, control, low, high):
    # Increment modulo four, conditioned on control.
    # Apply the carry before toggling the low bit.
    circuit.ccx(control, low, high)
    circuit.cx(control, low)

def controlled_increment_two(circuit, control, high):
    # Increment by two modulo four.
    circuit.cx(control, high)

def inverse_qft(circuit, qubits):
    n = len(qubits)

    for i in range(n // 2):
        circuit.swap(qubits[i], qubits[n-i-1])

    for j in reversed(range(n)):
        for k in reversed(range(j+1, n)):
            circuit.cp(
                -np.pi / (2 ** (k-j)),
                qubits[k],
                qubits[j]
            )
        circuit.h(qubits[j])

def validate_controlled_operation(increment):
    checks = 0

    for control_value in (0, 1):
        for exponent in range(4):
            test = QuantumCircuit(3)

            # q0 = control, q1 = low, q2 = high
            if control_value:
                test.x(0)

            if exponent & 1:
                test.x(1)

            if exponent & 2:
                test.x(2)

            if increment == 1:
                controlled_increment(test, 0, 1, 2)
            else:
                controlled_increment_two(test, 0, 2)

            state = Statevector.from_instruction(test)
            probabilities = state.probabilities()
            observed = int(np.argmax(probabilities))

            expected_exponent = (
                exponent + increment * control_value
            ) % 4

            expected = (
                control_value
                + (expected_exponent % 2) * 2
                + (expected_exponent // 2) * 4
            )

            if observed != expected:
                raise RuntimeError(
                    f"Arithmetic validation failed: "
                    f"control={control_value}, exponent={exponent}, "
                    f"observed={observed}, expected={expected}"
                )

            checks += 1

    return checks

# Validate both controlled arithmetic operations.
checks_u2 = validate_controlled_operation(1)
checks_u4 = validate_controlled_operation(2)

# Build the reduced six-qubit phase-estimation circuit.
circuit = QuantumCircuit(COUNT_QUBITS + WORK_QUBITS)

count = list(range(COUNT_QUBITS))
work_low = COUNT_QUBITS
work_high = COUNT_QUBITS + 1

# Work register starts in encoded state 00, representing 1.
for qubit in count:
    circuit.h(qubit)

# Controlled U^(2^j) operations.
# U is multiplication by 2 modulo 15.
for j in range(COUNT_QUBITS):
    if j == 0:
        controlled_increment(
            circuit, count[j], work_low, work_high
        )
    elif j == 1:
        controlled_increment_two(
            circuit, count[j], work_high
        )
    # j=2 and j=3 have multiplier 1 modulo 15.

inverse_qft(circuit, count)

# Measurements of the phase register.
measured = circuit.copy()
measured.measure_all()

# Ideal statevector simulation.
state = Statevector.from_instruction(circuit)
probabilities = state.probabilities()

phase_probabilities = []

for phase_value in range(2 ** COUNT_QUBITS):
    probability = sum(
        probabilities[
            phase_value + (work_value << COUNT_QUBITS)
        ]
        for work_value in range(2 ** WORK_QUBITS)
    )
    phase_probabilities.append(float(probability))

phase_probabilities = np.array(phase_probabilities)
phase_probabilities /= phase_probabilities.sum()

rng = np.random.default_rng(SEED)

samples = rng.choice(
    2 ** COUNT_QUBITS,
    size=SHOTS,
    p=phase_probabilities
)

counts = Counter(int(x) for x in samples)

# Classical order and factor recovery.
candidate_orders = set()
recovered_factors = set()

for measured_value, frequency in counts.most_common():
    phase = Fraction(
        measured_value, 2 ** COUNT_QUBITS
    ).limit_denominator(N)

    if phase.numerator == 0:
        continue

    order = phase.denominator

    if pow(A, order, N) == 1:
        candidate_orders.add(order)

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
    "experiment": "QS-001-EXP002",
    "algorithm": "Shor order-finding",
    "modulus": N,
    "base": A,
    "work_register_encoding": {
        "00": 1,
        "01": 2,
        "10": 4,
        "11": 8
    },
    "counting_qubits": COUNT_QUBITS,
    "work_qubits": WORK_QUBITS,
    "total_logical_qubits": COUNT_QUBITS + WORK_QUBITS,
    "shots": SHOTS,
    "seed": SEED,
    "qiskit_version": qiskit.__version__,
    "arithmetic_validation": {
        "controlled_u2_checks": checks_u2,
        "controlled_u4_checks": checks_u4,
        "total_checks": checks_u2 + checks_u4,
        "all_passed": True
    },
    "circuit_depth": circuit.depth(),
    "circuit_gates": circuit.size(),
    "phase_counts": {
        str(k): int(v) for k, v in sorted(counts.items())
    },
    "candidate_orders": sorted(candidate_orders),
    "recovered_factors": factors,
    "factorisation_success": factors == [3, 5],
    "hardware_execution": False,
    "limitations": [
        "Ideal statevector simulation",
        "Reduced mathematical example N=15",
        "Two-bit encoding valid on the four-state modular multiplication orbit",
        "Not a general-purpose modular multiplier",
        "Not a demonstration of breaking production blockchain signatures"
    ]
}

Path(sys.argv[1]).write_text(
    json.dumps(output, indent=2),
    encoding="utf-8"
)

print("QNOID QUANTUMSHIELD QS-001 EXP-002")
print("ALGORITHM: Optimised Shor order-finding")
print("ARITHMETIC CHECKS:", checks_u2 + checks_u4)
print("ARITHMETIC VALIDATION: PASS")
print("LOGICAL QUBITS:", COUNT_QUBITS + WORK_QUBITS)
print("CIRCUIT DEPTH:", circuit.depth())
print("TOTAL GATES:", circuit.size())
print("SIMULATED SHOTS:", SHOTS)
print("TOP PHASES:", counts.most_common(4))
print("CANDIDATE ORDERS:", sorted(candidate_orders))
print("RECOVERED FACTORS:", factors)
print("FACTORIZATION:", "PASS" if factors == [3, 5] else "FAIL")
print("HARDWARE EXECUTION: FALSE")

if factors != [3, 5]:
    raise RuntimeError("Expected factors 3 and 5 were not recovered.")
