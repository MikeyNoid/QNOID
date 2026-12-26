from math import pi

from qiskit import QuantumCircuit
from qiskit.circuit.library import (
    DraperQFTAdder,
    IntegerComparator,
    QFTGate,
    CPhaseGate,
    CDKMRippleCarryAdder,
)


def build_mod17_reference():
    n = 6
    p = 17
    total = 18

    a = list(range(6))
    b = list(range(6, 12))
    flag = 12
    anc = list(range(13, 18))

    circuit = QuantumCircuit(total, name="QS002_MOD17_REFERENCE")

    adder = DraperQFTAdder(n, kind="fixed")
    comparator = IntegerComparator(n, p, geq=True)

    circuit.compose(adder, qubits=a+b, inplace=True)
    circuit.compose(
        comparator, qubits=b+[flag]+anc, inplace=True
    )

    subtractor = QuantumCircuit(n+1)
    subtractor.append(QFTGate(n), list(range(n)))

    for j in range(n):
        angle = 2*pi*(64-p)*(2**j)/(2**n)
        subtractor.append(CPhaseGate(angle), [n, j])

    subtractor.append(QFTGate(n).inverse(), list(range(n)))
    circuit.compose(subtractor, qubits=b+[flag], inplace=True)

    full = CDKMRippleCarryAdder(n, kind="full")
    mapping = [None] * full.num_qubits

    for register in full.qregs:
        for j, qubit in enumerate(register):
            index = full.find_bit(qubit).index

            if register.name == "cin":
                mapping[index] = anc[0]
            elif register.name == "a":
                mapping[index] = b[j]
            elif register.name == "b":
                mapping[index] = a[j]
            elif register.name == "cout":
                mapping[index] = anc[1]

    if any(q is None for q in mapping):
        raise RuntimeError("Incomplete reversible-adder mapping.")

    circuit.x(anc[0])

    for q in a:
        circuit.x(q)

    circuit.compose(full, qubits=mapping, inplace=True)
    circuit.x(flag)
    circuit.cx(anc[1], flag)
    circuit.compose(full.inverse(), qubits=mapping, inplace=True)

    for q in a:
        circuit.x(q)

    circuit.x(anc[0])

    return circuit
