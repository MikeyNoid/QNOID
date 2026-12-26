"""Reversible prime-field addition over F17."""

from qiskit import QuantumCircuit

from research.quantumshield.heron_math.arithmetic.ripple_adder import (
    build_ripple_adder,
)


def increment_at(qc, register, start, control=None):
    """Add 2**start to a binary register."""

    for i in reversed(range(start + 1, len(register))):
        controls = list(register[start:i])

        if control is not None:
            controls.insert(0, control)

        if len(controls) == 1:
            qc.cx(controls[0], register[i])
        else:
            qc.mcx(controls, register[i])

    if control is None:
        qc.x(register[start])
    else:
        qc.cx(control, register[start])


def constant_add_17(controlled=False):
    """Add 17 modulo 64, optionally under a control."""

    qc = QuantumCircuit(7 if controlled else 6)

    register = list(range(6))
    control = 6 if controlled else None

    increment_at(qc, register, 0, control)
    increment_at(qc, register, 4, control)

    return qc


def build_modular_addition_17():
    """
    For valid field elements a,b in [0,16]:

    |a,b,0000> -> |a,(a+b)%17,0000>
    """

    qc = QuantumCircuit(14, name="HERON_MODADD_17")

    a = list(range(5)) + [10]
    b = list(range(5, 10)) + [11]

    carry = 12
    flag = 13

    adder = build_ripple_adder(6)
    mapping = a + b + [carry]

    # Compute the full sum without five-bit overflow.
    qc.compose(adder, qubits=mapping, inplace=True)

    # Subtract the prime.
    qc.compose(
        constant_add_17().inverse(),
        qubits=b,
        inplace=True,
    )

    # Record whether subtraction underflowed.
    qc.cx(b[5], flag)

    # Restore the prime only when subtraction underflowed.
    qc.compose(
        constant_add_17(controlled=True),
        qubits=b + [flag],
        inplace=True,
    )

    # Clear the reduction flag using result versus input A.
    qc.compose(
        adder.inverse(),
        qubits=mapping,
        inplace=True,
    )

    qc.cx(b[5], flag)
    qc.x(flag)

    qc.compose(
        adder,
        qubits=mapping,
        inplace=True,
    )

    qc.metadata = {
        "operation": "prime_field_addition",
        "modulus": 17,
        "data_width": 5,
        "workspace_qubits": 4,
        "preserves_a": True,
        "valid_input_range": [0, 16],
        "precomputed_lookup": False,
    }

    return qc
