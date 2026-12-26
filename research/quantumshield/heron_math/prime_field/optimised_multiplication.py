"""Optimised reversible multiply-accumulate over F17."""

from qiskit import QuantumCircuit

from research.quantumshield.heron_math.prime_field.modular_addition import (
    build_modular_addition_17,
)

from research.quantumshield.heron_math.prime_field.modular_doubling import (
    build_modular_doubling_17,
)

from research.quantumshield.heron_math.prime_field.modular_multiplication import (
    append_controlled_adder,
)


def build_optimised_multiply_accumulate_17():
    """
    |a,b,z,0000> -> |a,b,(z+a*b)%17,0000>

    Valid field inputs: 0 through 16.
    """

    qc = QuantumCircuit(
        19,
        name="HERON_OPT_MODMUL_17",
    )

    a = list(range(5))
    b = list(range(5, 10))
    z = list(range(10, 15))
    workspace = list(range(15, 19))

    adder = build_modular_addition_17()
    doubler = build_modular_doubling_17()

    add_mapping = a + z + workspace
    double_mapping = a + workspace[:2]

    for bit in range(5):

        append_controlled_adder(
            qc,
            adder,
            add_mapping,
            b[bit],
        )

        if bit < 4:
            qc.compose(
                doubler,
                qubits=double_mapping,
                inplace=True,
            )

    inverse_doubler = doubler.inverse()

    for _ in range(4):
        qc.compose(
            inverse_doubler,
            qubits=double_mapping,
            inplace=True,
        )

    qc.metadata = {
        "operation": "optimised_multiply_accumulate",
        "modulus": 17,
        "workspace_qubits": 4,
        "controlled_additions": 5,
        "forward_doublings": 4,
        "inverse_doublings": 4,
        "preserves_inputs": True,
        "precomputed_lookup": False,
    }

    return qc
