"""Controlled reversible translation on the F17 toy curve."""

from qiskit import QuantumCircuit

from research.quantumshield.heron_math.elliptic_curve.affine_curve import (
    is_on_curve,
    negate,
)

from research.quantumshield.heron_math.elliptic_curve.point_encoding import (
    encode_point,
)

from research.quantumshield.heron_math.elliptic_curve.point_addition import (
    build_point_addition_17,
)


def build_controlled_translation_17(public_point):
    """
    |c,P,0> -> |c,P+cR,0>

    R is a fixed public point on the F17 curve.

    Registers:
        control: 0
        point: 1-11
        temporary point: 12-22
        conditional public point: 23-33
        arithmetic workspace: 34-98

    All temporary registers must start at zero.
    """

    if not is_on_curve(public_point):
        raise ValueError("Invalid public curve point.")

    qc = QuantumCircuit(
        99,
        name="HERON_CONTROLLED_TRANSLATION",
    )

    control = 0

    point = list(range(1, 12))
    temporary = list(range(12, 23))
    public = list(range(23, 34))
    workspace = list(range(34, 99))

    infinity_encoding = encode_point(None)

    forward_encoding = encode_point(
        public_point
    )

    reverse_encoding = encode_point(
        negate(public_point)
    )

    addition = build_point_addition_17()

    # Prepare infinity when control=0,
    # or public_point when control=1.

    for i in range(11):

        if (infinity_encoding >> i) & 1:
            qc.x(public[i])

        if (
            (infinity_encoding ^ forward_encoding) >> i
        ) & 1:

            qc.cx(
                control,
                public[i],
            )

    # Compute P+cR into the temporary register.

    qc.compose(
        addition,
        qubits=(
            point
            + public
            + temporary
            + workspace
        ),
        inplace=True,
    )

    # Move the translated point into the main register.

    for i in range(11):

        qc.swap(
            point[i],
            temporary[i],
        )

    # Change the conditional public point from
    # cR to -cR.

    for i in range(11):

        if (
            (forward_encoding ^ reverse_encoding) >> i
        ) & 1:

            qc.cx(
                control,
                public[i],
            )

    # XOR (P+cR)-cR into the temporary register,
    # clearing the original point.

    qc.compose(
        addition,
        qubits=(
            point
            + public
            + temporary
            + workspace
        ),
        inplace=True,
    )

    # Restore the conditional public register.

    for i in range(11):

        if (
            (infinity_encoding ^ reverse_encoding) >> i
        ) & 1:

            qc.cx(
                control,
                public[i],
            )

        if (infinity_encoding >> i) & 1:
            qc.x(public[i])

    qc.metadata = {
        "operation": "controlled_point_translation",
        "modulus": 17,
        "curve_order": 19,
        "public_point": public_point,
        "data_qubits": 12,
        "workspace_qubits": 87,
        "precomputed_lookup": False,
    }

    return qc
