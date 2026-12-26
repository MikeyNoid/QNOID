"""Coherent reversible point classification over F17."""

from qiskit import QuantumCircuit


CLASS_NAMES = (
    "ordinary",
    "doubling",
    "opposite",
    "first_infinity",
    "second_infinity",
    "both_infinity",
)


def build_point_classification_17():
    """
    Classify two canonically encoded elliptic curve points.

    Registers:
        first point:  0-10
        second point: 11-21
        class flags:  22-27
        workspace:    28-37

    Exactly one classification flag is toggled for
    valid canonical curve point inputs.

    Input points are preserved.
    Workspace must start at zero and is restored.
    """

    qc = QuantumCircuit(
        38,
        name="HERON_POINT_CLASSIFICATION",
    )

    first = list(range(11))
    second = list(range(11, 22))

    ordinary = 22
    doubling = 23
    opposite = 24
    first_infinity = 25
    second_infinity = 26
    both_infinity = 27

    differences = list(range(28, 38))

    infinity1 = first[10]
    infinity2 = second[10]

    # Compute coordinate differences using XOR.
    for i in range(10):

        qc.cx(first[i], differences[i])
        qc.cx(second[i], differences[i])

    # Both points at infinity.
    qc.ccx(
        infinity1,
        infinity2,
        both_infinity,
    )

    # First point at infinity only.
    qc.x(infinity2)

    qc.ccx(
        infinity1,
        infinity2,
        first_infinity,
    )

    qc.x(infinity2)

    # Second point at infinity only.
    qc.x(infinity1)

    qc.ccx(
        infinity1,
        infinity2,
        second_infinity,
    )

    qc.x(infinity1)

    # Remaining cases require both points finite.
    qc.x(infinity1)
    qc.x(infinity2)

    # Start ordinary flag for all finite pairs.
    qc.ccx(
        infinity1,
        infinity2,
        ordinary,
    )

    # Invert x differences to detect equal x.
    for q in differences[:5]:
        qc.x(q)

    # Equal x excludes ordinary addition.
    qc.mcx(
        [infinity1, infinity2]
        + differences[:5],
        ordinary,
    )

    # Equal x initially marks opposite points.
    qc.mcx(
        [infinity1, infinity2]
        + differences[:5],
        opposite,
    )

    # Equal x and equal y identify doubling.
    for q in differences[5:]:
        qc.x(q)

    equal_controls = (
        [infinity1, infinity2]
        + differences
    )

    qc.mcx(
        equal_controls,
        doubling,
    )

    # Remove doubling cases from opposite flag.
    qc.mcx(
        equal_controls,
        opposite,
    )

    # Restore comparison workspace.
    for q in reversed(differences):
        qc.x(q)

    qc.x(infinity2)
    qc.x(infinity1)

    for i in reversed(range(10)):

        qc.cx(second[i], differences[i])
        qc.cx(first[i], differences[i])

    qc.metadata = {
        "operation": "point_classification",
        "modulus": 17,
        "curve_order": 19,
        "input_qubits": 22,
        "classification_qubits": 6,
        "workspace_qubits": 10,
        "precomputed_lookup": False,
        "canonical_inputs_required": True,
    }

    return qc
