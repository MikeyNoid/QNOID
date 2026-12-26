"""Fresh reversible majority/unmajority ripple-carry adder."""

from qiskit import QuantumCircuit


def majority(qc, a, b, c):
    qc.cx(a, b)
    qc.cx(a, c)
    qc.ccx(c, b, a)


def unmajority_add(qc, a, b, c):
    qc.ccx(c, b, a)
    qc.cx(a, c)
    qc.cx(c, b)


def build_ripple_adder(width):
    """
    Preserve A, add A into B modulo 2**width,
    and restore the carry workspace.
    """

    if not isinstance(width, int) or width < 1:
        raise ValueError("Positive register width required.")

    qc = QuantumCircuit(
        2 * width + 1,
        name=f"HERON_RIPPLE_{width}",
    )

    a = list(range(width))
    b = list(range(width, 2 * width))
    carry = 2 * width

    for i in range(width):
        incoming = carry if i == 0 else a[i - 1]

        majority(qc, a[i], b[i], incoming)

    for i in reversed(range(width)):
        incoming = carry if i == 0 else a[i - 1]

        unmajority_add(qc, a[i], b[i], incoming)

    qc.metadata = {
        "operation": "in_place_ripple_addition",
        "width": width,
        "modulus": 2 ** width,
        "workspace_qubits": 1,
        "preserves_a": True,
        "precomputed_lookup": False,
    }

    return qc
