"""Optimised coherent reversible multiply-accumulate over F11."""

from qiskit import QuantumCircuit

from research.quantumshield.heron_math.prime_field.modular_addition_11 import (
    build_modular_addition_11,
)

from research.quantumshield.heron_math.prime_field.modular_doubling_11 import (
    build_modular_doubling_11,
)

from research.quantumshield.heron_math.prime_field.modular_multiplication import (
    append_controlled_adder,
)

FIELD_MODULUS = 11
COORDINATE_WIDTH = 4
LOGICAL_QUBITS = 16


def build_optimised_multiply_accumulate_11():
    """Implement |a,b,z,0000> -> |a,b,(z+a*b)%11,0000>.

    Valid field operands: 0 through 10.

    Qubits 0-3: operand a.
    Qubits 4-7: operand b.
    Qubits 8-11: accumulator z.
    Qubits 12-15: clean workspace.
    """

    qc = QuantumCircuit(
        LOGICAL_QUBITS,
        name="HERON_OPT_MODMUL_11"
    )

    a = list(range(4))
    b = list(range(4, 8))
    z = list(range(8, 12))
    workspace = list(range(12, 16))

    adder = build_modular_addition_11()
    doubler = build_modular_doubling_11()

    add_mapping = a + z + workspace
    double_mapping = a + workspace[:2]

    for bit in range(4):

        append_controlled_adder(
            qc,
            adder,
            add_mapping,
            b[bit]
        )

        if bit < 3:

            qc.compose(
                doubler,
                qubits=double_mapping,
                inplace=True
            )

    inverse_doubler = doubler.inverse()

    for _ in range(3):

        qc.compose(
            inverse_doubler,
            qubits=double_mapping,
            inplace=True
        )

    qc.metadata = {
        "operation": "optimised_multiply_accumulate",
        "modulus": 11,
        "data_width": 4,
        "workspace_qubits": 4,
        "controlled_additions": 4,
        "forward_doublings": 3,
        "inverse_doublings": 3,
        "preserves_inputs": True,
        "precomputed_lookup": False
    }

    return qc
