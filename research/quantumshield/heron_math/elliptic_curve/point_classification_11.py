"""Coherent reversible point classification over F11."""

from qiskit import QuantumCircuit


CLASS_NAMES = (
    "ordinary",
    "doubling",
    "opposite",
    "first_infinity",
    "second_infinity",
    "both_infinity"
)


def build_point_classification_11():
    """
    Classify two canonical points on the selected F11 curve.

    Registers:
        first point:   0-8
        second point:  9-17
        class flags:  18-23
        workspace:    24-31

    Exactly one classification flag is toggled for
    valid canonical curve point inputs.

    Input points are preserved.
    Workspace must start at zero and is restored.

    The selected curve has order seven and no finite
    points with zero y-coordinate.
    """

    qc = QuantumCircuit(
        32,
        name="HERON_POINT_CLASSIFICATION_11"
    )

    first = list(range(9))
    second = list(range(9, 18))

    ordinary = 18
    doubling = 19
    opposite = 20
    first_infinity = 21
    second_infinity = 22
    both_infinity = 23

    differences = list(range(24, 32))

    infinity1 = first[8]
    infinity2 = second[8]

    # Compute coordinate XOR differences.

    for i in range(8):

        qc.cx(first[i], differences[i])
        qc.cx(second[i], differences[i])

    # Both points at infinity.

    qc.ccx(
        infinity1,
        infinity2,
        both_infinity
    )

    # First point at infinity only.

    qc.x(infinity2)

    qc.ccx(
        infinity1,
        infinity2,
        first_infinity
    )

    qc.x(infinity2)

    # Second point at infinity only.

    qc.x(infinity1)

    qc.ccx(
        infinity1,
        infinity2,
        second_infinity
    )

    qc.x(infinity1)

    # Remaining cases require finite points.

    qc.x(infinity1)
    qc.x(infinity2)

    qc.ccx(
        infinity1,
        infinity2,
        ordinary
    )

    # Detect equal x coordinates.

    for q in differences[:4]:

        qc.x(q)

    equal_x = (
        [infinity1, infinity2]
        + differences[:4]
    )

    qc.mcx(equal_x, ordinary)
    qc.mcx(equal_x, opposite)

    # Equal x and equal y identify doubling.

    for q in differences[4:]:

        qc.x(q)

    equal_controls = (
        [infinity1, infinity2]
        + differences
    )

    qc.mcx(equal_controls, doubling)
    qc.mcx(equal_controls, opposite)

    # Restore comparison workspace.

    for q in reversed(differences):

        qc.x(q)

    qc.x(infinity2)
    qc.x(infinity1)

    for i in reversed(range(8)):

        qc.cx(second[i], differences[i])
        qc.cx(first[i], differences[i])

    qc.metadata = {
        "operation": "point_classification",
        "modulus": 11,
        "curve_order": 7,
        "input_qubits": 18,
        "classification_qubits": 6,
        "workspace_qubits": 8,
        "precomputed_lookup": False,
        "canonical_inputs_required": True
    }

    return qc
