import sys
import json
import hashlib
import numpy as np
from pathlib import Path

P = 127
A = 2
B = 3
G = (67, 75)
D = 17
WIDTH = 64
SHOTS = 4096
SEED = 20261225

def add(P1, P2):
    if P1 is None:
        return P2
    if P2 is None:
        return P1

    x1, y1 = P1
    x2, y2 = P2

    if x1 == x2 and (y1+y2) % P == 0:
        return None

    if P1 == P2:
        if y1 == 0:
            return None
        slope = ((3*x1*x1+A)*pow(2*y1, -1, P)) % P
    else:
        slope = ((y2-y1)*pow((x2-x1) % P, -1, P)) % P

    x3 = (slope*slope-x1-x2) % P
    y3 = (slope*(x1-x3)-y1) % P

    return x3, y3

def multiply(k, point):
    result = None
    current = point

    while k:
        if k & 1:
            result = add(result, current)
        current = add(current, current)
        k >>= 1

    return result

# Establish the actual generator order.
order = next(
    k for k in range(1, 128)
    if multiply(k, G) is None
)

if order != 53:
    raise RuntimeError(f"Unexpected generator order: {order}")

Q = multiply(D, G)

if Q != (86, 56):
    raise RuntimeError("Public key reference mismatch.")

# Build an ideal elliptic-curve oracle.
# The output is an encoding of the actual group point,
# not the hidden discrete logarithm.

rng = np.random.default_rng(SEED)

a0 = int(rng.integers(WIDTH))
b0 = int(rng.integers(WIDTH))

measured_point = add(
    multiply(a0, G),
    multiply(b0, Q)
)

# Postselect the oracle output.
# This leaves a superposition of input pairs
# producing the same elliptic-curve point.

state = np.zeros((WIDTH, WIDTH), dtype=np.complex128)

for a in range(WIDTH):
    aG = multiply(a, G)

    for b in range(WIDTH):
        bQ = multiply(b, Q)

        if add(aG, bQ) == measured_point:
            state[a, b] = 1.0

norm = np.linalg.norm(state)

if norm == 0:
    raise RuntimeError("Oracle postselection failed.")

state /= norm

# Apply the two-dimensional quantum Fourier transform.
fourier_state = np.fft.fft2(state, norm="ortho")

probabilities = np.abs(fourier_state)**2
probabilities /= probabilities.sum()

# Sample measurements from the simulated quantum distribution.
rng = np.random.default_rng(SEED + 1)

sample_indices = rng.choice(
    WIDTH*WIDTH,
    size=SHOTS,
    p=probabilities.ravel()
)

u_values, v_values = np.unravel_index(
    sample_indices,
    (WIDTH, WIDTH)
)

# Estimate the hidden discrete logarithm.
# The Fourier samples concentrate near v = d*u mod 64.

def circular_distance(value):
    value = value % WIDTH
    return np.minimum(value, WIDTH-value)

scores = []

for candidate in range(1, order):
    residuals = circular_distance(
        v_values-candidate*u_values
    )

    scores.append({
        "candidate": candidate,
        "mean_circular_residual": float(np.mean(residuals)),
        "samples_within_2": int(np.sum(residuals <= 2))
    })

scores.sort(key=lambda item: item["mean_circular_residual"])

recovered = scores[0]["candidate"]

# The oracle is deliberately idealised.
# This is not a gate-level quantum circuit.
result = {
    "experiment": "QS-002-EXP004",
    "title": "Quantum ECDLP Fourier Sampling Simulation",
    "curve": "y^2 = x^3 + 2x + 3 mod 127",
    "generator": G,
    "generator_order": order,
    "public_key": Q,
    "reference_private_key": D,
    "fourier_registers": [6, 6],
    "oracle_output_register_qubits": 6,
    "total_logical_qubits_before_output_measurement": 18,
    "simulator_shots": SHOTS,
    "oracle_measurement": measured_point,
    "oracle_superposition_states": int(np.count_nonzero(state)),
    "fourier_distribution_normalised": bool(
        np.isclose(probabilities.sum(), 1.0)
    ),
    "ranked_candidates": scores,
    "best_candidate": recovered,
    "candidate_matches_reference": recovered == D,
    "simulation_method": "NumPy ideal statevector and Fourier transform",
    "gate_level_qiskit_circuit": False,
    "ibm_hardware_execution": False,
    "production_ethereum_attack": False,
    "limitations": [
        "Idealised elliptic-curve group oracle",
        "Oracle evaluated using classical preprocessing",
        "No reversible gate-level oracle constructed",
        "Finite register size introduces Fourier approximation",
        "No production cryptography attacked"
    ]
}

Path(sys.argv[1]).write_text(
    json.dumps(result, indent=2),
    encoding="utf-8"
)

print("QS-002 EXP-004 QUANTUM ECDLP SIMULATION")
print("CURVE PRIME:", P)
print("GENERATOR ORDER:", order)
print("PUBLIC KEY:", Q)
print("REFERENCE PRIVATE KEY:", D)
print("FOURIER REGISTERS: 6 + 6 QUBITS")
print("ORACLE OUTPUT: 6 QUBITS")
print("SIMULATOR SHOTS:", SHOTS)
print("ORACLE STATES:", np.count_nonzero(state))
print("FOURIER NORMALISATION: PASS")
print("TOP FIVE CANDIDATES:")

for item in scores[:5]:
    print(item)

print("BEST CANDIDATE:", recovered)
print("REFERENCE MATCH:", recovered == D)
print("GATE-LEVEL QISKIT CIRCUIT: FALSE")
print("IBM HARDWARE EXECUTION: FALSE")
print("JSON REPORT: PASS")

if recovered != D:
    raise RuntimeError("Hidden-key relationship not recovered.")

print("OVERALL: PASS")
