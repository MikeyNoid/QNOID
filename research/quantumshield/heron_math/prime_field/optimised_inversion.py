"""Clean-output modular inversion over F17."""

from qiskit import QuantumCircuit

from research.quantumshield.heron_math.prime_field.optimised_multiplication import (
    build_optimised_multiply_accumulate_17,
)

from research.quantumshield.heron_math.prime_field.modular_squaring import (
    build_modular_square_accumulate_17,
)


def build_optimised_inverse_17():
    """
    |a,z,0> -> |a,z+inverse(a) mod 17,0>

    Inputs a and z must be valid field elements.
    Zero contributes zero by convention.
    """

    qc = QuantumCircuit(
        39,
        name="HERON_OPTIMISED_MODINV_17",
    )

    a = list(range(5))
    z = list(range(5, 10))

    a2 = list(range(10, 15))
    a3 = list(range(15, 20))
    a6 = list(range(20, 25))
    a12 = list(range(25, 30))

    square_workspace = list(range(30, 39))
    multiply_workspace = square_workspace[-4:]

    square = build_modular_square_accumulate_17()

    multiply = (
        build_optimised_multiply_accumulate_17()
    )

    compute = QuantumCircuit(39)

    compute.compose(
        square,
        qubits=a + a2 + square_workspace,
        inplace=True,
    )

    compute.compose(
        multiply,
        qubits=a2 + a + a3 + multiply_workspace,
        inplace=True,
    )

    compute.compose(
        square,
        qubits=a3 + a6 + square_workspace,
        inplace=True,
    )

    compute.compose(
        square,
        qubits=a6 + a12 + square_workspace,
        inplace=True,
    )

    qc.compose(
        compute,
        inplace=True,
    )

    # Accumulate a^15 directly into the output.
    qc.compose(
        multiply,
        qubits=a12 + a3 + z + multiply_workspace,
        inplace=True,
    )

    # Restore intermediate powers and workspace.
    qc.compose(
        compute.inverse(),
        inplace=True,
    )

    qc.metadata = {
        "operation": "prime_field_inverse_accumulate",
        "modulus": 17,
        "data_qubits": 10,
        "workspace_qubits": 29,
        "addition_chain": [1, 2, 3, 6, 12, 15],
        "zero_convention": "zero_contribution",
        "precomputed_lookup": False,
    }

    return qc
