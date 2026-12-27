"""Clean-output reversible modular inversion over F11."""

from qiskit import QuantumCircuit

from research.quantumshield.heron_math.prime_field.modular_squaring_11 import (
    build_modular_square_accumulate_11,
)

from research.quantumshield.heron_math.prime_field.optimised_multiplication_11 import (
    build_optimised_multiply_accumulate_11,
)

FIELD_MODULUS = 11
COORDINATE_WIDTH = 4
LOGICAL_QUBITS = 28


def build_optimised_inverse_11():
    """Implement |a,z,0> -> |a,(z+a^9)%11,0>.

    Valid field elements: 0 through 10.
    Zero contributes zero by convention.

    Qubits 0-3: operand a.
    Qubits 4-7: accumulator z.
    Qubits 8-11: intermediate a^2.
    Qubits 12-15: intermediate a^4.
    Qubits 16-19: intermediate a^8.
    Qubits 20-27: shared arithmetic workspace.

    All intermediate registers are coherently uncomputed.
    """

    qc = QuantumCircuit(
        LOGICAL_QUBITS,
        name="HERON_OPTIMISED_MODINV_11"
    )

    a = list(range(4))
    z = list(range(4, 8))

    a2 = list(range(8, 12))
    a4 = list(range(12, 16))
    a8 = list(range(16, 20))

    square_workspace = list(range(20, 28))
    multiply_workspace = square_workspace[-4:]

    square = build_modular_square_accumulate_11()

    multiply = (
        build_optimised_multiply_accumulate_11()
    )

    compute = QuantumCircuit(LOGICAL_QUBITS)

    compute.compose(
        square,
        qubits=a + a2 + square_workspace,
        inplace=True
    )

    compute.compose(
        square,
        qubits=a2 + a4 + square_workspace,
        inplace=True
    )

    compute.compose(
        square,
        qubits=a4 + a8 + square_workspace,
        inplace=True
    )

    qc.compose(
        compute,
        inplace=True
    )

    qc.compose(
        multiply,
        qubits=a8 + a + z + multiply_workspace,
        inplace=True
    )

    qc.compose(
        compute.inverse(),
        inplace=True
    )

    qc.metadata = {
        "operation": "prime_field_inverse_accumulate",
        "modulus": 11,
        "data_qubits": 8,
        "workspace_qubits": 20,
        "addition_chain": [1, 2, 4, 8, 9],
        "zero_convention": "zero_contribution",
        "precomputed_lookup": False
    }

    return qc
