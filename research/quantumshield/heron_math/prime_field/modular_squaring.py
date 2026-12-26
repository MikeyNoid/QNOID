"""Reversible square-accumulate over F17."""

from qiskit import QuantumCircuit

from research.quantumshield.heron_math.prime_field.optimised_multiplication import (
    build_optimised_multiply_accumulate_17,
)


def build_modular_square_accumulate_17():
    """
    |a,z,000000000> -> |a,(z+a*a)%17,000000000>

    Valid field elements: 0 through 16.
    """

    qc = QuantumCircuit(
        19,
        name="HERON_MODSQUARE_17",
    )

    a = list(range(5))
    z = list(range(5, 10))
    copy = list(range(10, 15))
    workspace = list(range(15, 19))

    for i in range(5):
        qc.cx(a[i], copy[i])

    multiplier = (
        build_optimised_multiply_accumulate_17()
    )

    qc.compose(
        multiplier,
        qubits=a + copy + z + workspace,
        inplace=True,
    )

    for i in reversed(range(5)):
        qc.cx(a[i], copy[i])

    qc.metadata = {
        "operation": "prime_field_square_accumulate",
        "modulus": 17,
        "data_qubits": 10,
        "workspace_qubits": 9,
        "preserves_input": True,
        "precomputed_lookup": False,
    }

    return qc
