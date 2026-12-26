"""Coherent temporary logical-AND for Heron compilation."""

from qiskit import QuantumCircuit


def build_logical_and():
    """Relative-phase AND on two controls and clean workspace."""

    qc = QuantumCircuit(3, name="HERON_AND")

    qc.h(2)
    qc.t(2)
    qc.cx(1, 2)
    qc.tdg(2)
    qc.cx(0, 2)
    qc.t(2)
    qc.cx(1, 2)
    qc.tdg(2)
    qc.h(2)

    return qc


def build_logical_and_uncompute():
    """Coherently reverse the temporary AND."""

    return build_logical_and().inverse()


def build_controlled_and_xor():
    """Preserve controls, XOR target, restore workspace."""

    qc = QuantumCircuit(4, name="HERON_AND_XOR")

    qc.compose(
        build_logical_and(),
        qubits=[0, 1, 2],
        inplace=True,
    )

    qc.cx(2, 3)

    qc.compose(
        build_logical_and_uncompute(),
        qubits=[0, 1, 2],
        inplace=True,
    )

    return qc
