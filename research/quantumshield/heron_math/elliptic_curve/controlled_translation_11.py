"""Controlled reversible translation on the F11 toy curve."""

from qiskit import QuantumCircuit

from research.quantumshield.heron_math.elliptic_curve.affine_curve_11 import (
    is_on_curve,
    negate,
)

from research.quantumshield.heron_math.elliptic_curve.point_encoding_11 import (
    encode_point,
)

from research.quantumshield.heron_math.elliptic_curve.point_addition_11 import (
    build_point_addition_11,
)


def build_controlled_translation_11(public_point):
    """
    Controlled reversible translation on the educational F11 curve.

    Curve:
        y^2 = x^3 + 2*x + 7 mod 11

    Curve order: 7

    Transformation:
        |c,P,0> -> |c,P+cR,0>

    R is a fixed public point on the curve.

    Registers:
        Control:           0
        Main point:        1-9
        Temporary point:   10-18
        Conditional point: 19-27
        Arithmetic space:  28-77

    Input points must use canonical encoding.
    All temporary registers start at zero and are restored.
    No precomputed point lookup arithmetic is used.
    """

    if not is_on_curve(public_point):
        raise ValueError("Invalid public curve point.")

    qc = QuantumCircuit(
        78,
        name="HERON_CONTROLLED_TRANSLATION_11"
    )

    control = 0

    point = list(range(1, 10))
    temporary = list(range(10, 19))
    public = list(range(19, 28))
    workspace = list(range(28, 78))

    infinity_encoding = encode_point(None)

    forward_encoding = encode_point(
        public_point
    )

    reverse_encoding = encode_point(
        negate(public_point)
    )

    addition = build_point_addition_11()

    # Prepare infinity for control=0,
    # or the fixed public point for control=1.

    for i in range(9):

        if (infinity_encoding >> i) & 1:
            qc.x(public[i])

        if (
            (infinity_encoding ^ forward_encoding) >> i
        ) & 1:
            qc.cx(control, public[i])

    # Compute the translated point.

    qc.compose(
        addition,
        qubits=(
            point
            + public
            + temporary
            + workspace
        ),
        inplace=True
    )

    # Move the translated point into the main register.

    for i in range(9):
        qc.swap(point[i], temporary[i])

    # Change the conditional public point
    # to its additive inverse.

    for i in range(9):

        if (
            (forward_encoding ^ reverse_encoding) >> i
        ) & 1:
            qc.cx(control, public[i])

    # Clear the original point from temporary storage.

    qc.compose(
        addition,
        qubits=(
            point
            + public
            + temporary
            + workspace
        ),
        inplace=True
    )

    # Restore the conditional public register.

    for i in range(9):

        if (
            (infinity_encoding ^ reverse_encoding) >> i
        ) & 1:
            qc.cx(control, public[i])

        if (infinity_encoding >> i) & 1:
            qc.x(public[i])

    qc.metadata = {
        "operation": "controlled_point_translation",
        "modulus": 11,
        "curve_order": 7,
        "public_point": public_point,
        "data_qubits": 10,
        "workspace_qubits": 68,
        "precomputed_lookup": False,
        "canonical_inputs_required": True
    }

    return qc
