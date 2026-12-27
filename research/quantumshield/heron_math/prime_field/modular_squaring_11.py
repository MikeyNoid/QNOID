"""Coherent reversible square-accumulate over F11."""

from qiskit import QuantumCircuit

from research.quantumshield.heron_math.prime_field.optimised_multiplication_11 import (
    build_optimised_multiply_accumulate_11,
)

FIELD_MODULUS = 11
COORDINATE_WIDTH = 4
LOGICAL_QUBITS = 16


def build_modular_square_accumulate_11():
    """Implement |a,z,00000000> -> |a,(z+a*a)%11,00000000>.

    Valid field elements: 0 through 10.

    Qubits 0-3: operand a.
    Qubits 4-7: accumulator z.
    Qubits 8-11: temporary computational-basis register.
    Qubits 12-15: clean arithmetic workspace.

    Temporary correlations are coherently uncomputed.
    """

    qc = QuantumCircuit(
        LOGICAL_QUBITS,
        name="HERON_MODSQUARE_11"
    )

    a = list(range(4))
    z = list(range(4, 8))
    copy = list(range(8, 12))
    workspace = list(range(12, 16))

    for i in range(4):

        qc.cx(a[i], copy[i])

    multiplier = (
        build_optimised_multiply_accumulate_11()
    )

    qc.compose(
        multiplier,
        qubits=a + copy + z + workspace,
        inplace=True
    )

    for i in reversed(range(4)):

        qc.cx(a[i], copy[i])

    qc.metadata = {
        "operation": "prime_field_square_accumulate",
        "modulus": 11,
        "data_qubits": 8,
        "workspace_qubits": 8,
        "preserves_input": True,
        "precomputed_lookup": False
    }

    return qc
