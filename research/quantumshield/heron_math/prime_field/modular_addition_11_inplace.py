"""F11 clean modular addition candidate, with in-place flag cleanup."""

from qiskit import QuantumCircuit
from research.quantumshield.heron_math.arithmetic.ripple_adder import majority, unmajority_add
from research.quantumshield.heron_math.prime_field.modular_addition import increment_at


def build_sum_with_carry():
    qc = QuantumCircuit(10)
    a, b = list(range(4)), list(range(4, 8))
    carry, high = 8, 9
    for i in range(4):
        majority(qc, a[i], b[i], carry if i == 0 else a[i - 1])
    qc.cx(a[3], high)
    for i in reversed(range(4)):
        unmajority_add(qc, a[i], b[i], carry if i == 0 else a[i - 1])
    return qc


def build_inplace_modadd_11():
    """Preserve a; add to b modulo 11; restore three clean workspace bits."""
    qc = QuantumCircuit(11, name="F11_INPLACE_MODADD_CANDIDATE")
    a, b = list(range(4)), list(range(4, 8))
    carry, high, flag = 8, 9, 10
    mapping = a + b + [carry, high]
    sum_circuit = build_sum_with_carry()
    qc.compose(sum_circuit, mapping, inplace=True)

    const = QuantumCircuit(5)
    ctrl = QuantumCircuit(6)
    for bit in (0, 1, 3):
        increment_at(const, list(range(5)), bit)
        increment_at(ctrl, list(range(5)), bit, 5)
    qc.compose(const.inverse(), b + [high], inplace=True)
    qc.cx(high, flag)
    qc.compose(ctrl, b + [high, flag], inplace=True)

    # Compare the reduced sum against a by reversible subtraction,
    # clear the stored correction flag, and restore the reduced sum.
    qc.compose(sum_circuit.inverse(), mapping, inplace=True)
    qc.cx(high, flag)
    qc.x(flag)
    qc.compose(sum_circuit, mapping, inplace=True)
    return qc
