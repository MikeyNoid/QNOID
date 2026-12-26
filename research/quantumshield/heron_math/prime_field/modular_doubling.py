"""Reversible modular doubling over F17."""

from qiskit import QuantumCircuit


def build_modular_doubling_17():
    """
    For x in [0,16]:

    |x,00> -> |2*x mod 17,00>
    """

    qc = QuantumCircuit(
        7,
        name="HERON_MODDOUBLE_17",
    )

    x = list(range(6))
    flag = 6

    # Shift left into a clean overflow qubit.
    for bit in reversed(range(5)):
        qc.swap(x[bit], x[bit + 1])

    # Doubled input is even and lies in [0,32].
    # Reduction is needed for 18,20,...,32.

    qc.cx(x[5], flag)

    # OR of bits 1,2,3, conditional on bit 4.
    for bit in (1, 2, 3):
        qc.ccx(x[4], x[bit], flag)

    for i, j in ((1, 2), (1, 3), (2, 3)):
        qc.mcx([x[4], x[i], x[j]], flag)

    qc.mcx(
        [x[4], x[1], x[2], x[3]],
        flag,
    )

    # Conditional subtraction of 17:
    # subtract 1 and subtract 16.

    qc.cx(flag, x[0])

    for bit in range(1, 6):
        qc.mcx(
            [flag] + x[:bit],
            x[bit],
        )

    qc.cx(flag, x[4])
    qc.ccx(flag, x[4], x[5])

    # Reduced results are odd; unreduced results even.
    qc.cx(x[0], flag)

    qc.metadata = {
        "operation": "prime_field_doubling",
        "modulus": 17,
        "workspace_qubits": 2,
        "precomputed_lookup": False,
    }

    return qc
