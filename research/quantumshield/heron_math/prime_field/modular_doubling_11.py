"""Coherent reversible modular doubling over F11."""

from qiskit import QuantumCircuit

from research.quantumshield.heron_math.prime_field.modular_addition import (
    increment_at,
)

FIELD_MODULUS = 11
COORDINATE_WIDTH = 4
LOGICAL_QUBITS = 6


def build_modular_doubling_11():
    """Implement |a,00> -> |2*a mod 11,00>.

    Valid input domain: 0 <= a < 11.

    Qubits 0-3: field operand.
    Qubit 4: clean overflow.
    Qubit 5: clean reduction flag.
    """

    qc = QuantumCircuit(
        LOGICAL_QUBITS,
        name="HERON_MODDOUBLE_11"
    )

    x = list(range(5))
    flag = 5

    # Shift left into clean overflow.
    for bit in reversed(range(4)):
        qc.swap(x[bit], x[bit + 1])

    # Detect modular reduction.
    # Conditions are mutually exclusive
    # over the valid doubled input domain.

    qc.cx(x[4], flag)
    qc.ccx(x[3], x[2], flag)

    # Controlled subtraction of 11.

    subtractor = QuantumCircuit(6)

    for bit in (0, 1, 3):
        increment_at(
            subtractor,
            list(range(5)),
            bit,
            5
        )

    qc.compose(
        subtractor.inverse(),
        x + [flag],
        inplace=True
    )

    # Restore the reduction flag using parity.

    qc.cx(x[0], flag)

    qc.metadata = {
        "operation": "prime_field_doubling",
        "modulus": 11,
        "workspace_qubits": 2,
        "precomputed_lookup": False
    }

    return qc
