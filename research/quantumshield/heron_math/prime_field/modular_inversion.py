"""Reversible inversion over F17 using an addition chain."""

from qiskit import QuantumCircuit

from research.quantumshield.heron_math.prime_field.optimised_multiplication import (
    build_optimised_multiply_accumulate_17,
)

from research.quantumshield.heron_math.prime_field.modular_squaring import (
    build_modular_square_accumulate_17,
)


def build_modular_inverse_17():
    """
    |a,z,0...0> -> |a,z XOR inverse(a),0...0>

    Valid inputs: a in [0,16].
    Zero maps to zero by convention.
    """

    qc = QuantumCircuit(
        44,
        name="HERON_MODINV_17",
    )

    a = list(range(5))
    z = list(range(5, 10))

    a2 = list(range(10, 15))
    a3 = list(range(15, 20))
    a6 = list(range(20, 25))
    a12 = list(range(25, 30))
    a15 = list(range(30, 35))

    square_workspace = list(range(35, 44))
    multiply_workspace = square_workspace[-4:]

    square = build_modular_square_accumulate_17()
    multiply = build_optimised_multiply_accumulate_17()

    compute = QuantumCircuit(44)

    # a^2
    compute.compose(
        square,
        qubits=a + a2 + square_workspace,
        inplace=True,
    )

    # a^3 = a^2 * a
    compute.compose(
        multiply,
        qubits=a2 + a + a3 + multiply_workspace,
        inplace=True,
    )

    # a^6 = (a^3)^2
    compute.compose(
        square,
        qubits=a3 + a6 + square_workspace,
        inplace=True,
    )

    # a^12 = (a^6)^2
    compute.compose(
        square,
        qubits=a6 + a12 + square_workspace,
        inplace=True,
    )

    # a^15 = a^12 * a^3
    compute.compose(
        multiply,
        qubits=a12 + a3 + a15 + multiply_workspace,
        inplace=True,
    )

    qc.compose(compute, inplace=True)

    # XOR the inverse into the output.
    for i in range(5):
        qc.cx(a15[i], z[i])

    # Restore all intermediate registers.
    qc.compose(compute.inverse(), inplace=True)

    qc.metadata = {
        "operation": "prime_field_inverse_xor",
        "modulus": 17,
        "addition_chain": [1, 2, 3, 6, 12, 15],
        "workspace_qubits": 34,
        "zero_convention": "maps_to_zero",
        "precomputed_lookup": False,
    }

    return qc
