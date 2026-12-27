"""Coherent reversible modular addition over F11."""

from qiskit import QuantumCircuit

from research.quantumshield.heron_math.arithmetic.ripple_adder import (
    build_ripple_adder,
)

from research.quantumshield.heron_math.prime_field.modular_addition import (
    increment_at,
)

FIELD_MODULUS = 11
COORDINATE_WIDTH = 4
LOGICAL_QUBITS = 12


def constant_add_11(controlled=False):
    """Add 11 modulo 32, optionally controlled."""
    qc = QuantumCircuit(6 if controlled else 5)
    register = list(range(5))
    control = 5 if controlled else None

    for bit in (0, 1, 3):
        increment_at(qc, register, bit, control)

    return qc


def build_modular_addition_11():
    """Implement |a,b,0> -> |a,(a+b)%11,0>.

    Valid input domain: 0 <= a,b < 11.

    Qubits 0-3: first operand.
    Qubits 4-7: second operand.
    Qubits 8-11: clean workspace.
    """
    qc = QuantumCircuit(
        LOGICAL_QUBITS,
        name="HERON_MODADD_11"
    )

    a = list(range(4)) + [8]
    b = list(range(4, 8)) + [9]

    carry = 10
    flag = 11

    adder = build_ripple_adder(5)
    mapping = a + b + [carry]

    qc.compose(adder, mapping, inplace=True)

    qc.compose(
        constant_add_11().inverse(),
        b,
        inplace=True
    )

    qc.cx(b[4], flag)

    qc.compose(
        constant_add_11(True),
        b + [flag],
        inplace=True
    )

    qc.compose(
        adder.inverse(),
        mapping,
        inplace=True
    )

    qc.cx(b[4], flag)
    qc.x(flag)

    qc.compose(adder, mapping, inplace=True)

    return qc
