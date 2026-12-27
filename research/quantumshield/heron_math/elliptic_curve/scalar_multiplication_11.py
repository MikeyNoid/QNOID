"""Reversible scalar multiplication on the F11 educational curve."""

from qiskit import QuantumCircuit

from research.quantumshield.heron_math.elliptic_curve.affine_curve_11 import (
    GENERATOR,
    add,
    is_on_curve,
)

from research.quantumshield.heron_math.elliptic_curve.controlled_translation_11 import (
    build_controlled_translation_11,
)


def build_scalar_multiplication_11():
    """
    Three-bit scalar multiplication by the fixed educational generator.

    Curve:
        y^2 = x^3 + 2*x + 7 mod 11

    Generator:
        G = (6, 2)

    Generator order:
        7

    Transformation:
        |k,P,0> -> |k,P+kG,0>

    Registers:
        Scalar:           0-2
        Point:            3-11
        Shared workspace: 12-79

    All eight representable scalar values are supported.
    Scalar zero and scalar seven produce identity translation.

    The input point must use canonical encoding.
    All workspace starts at zero and is restored.

    Fixed public generator multiples are calculated during
    circuit construction. No scalar-output lookup table is used.
    """

    qc = QuantumCircuit(
        80,
        name="HERON_SCALAR_MULTIPLICATION_F11"
    )

    scalar = list(range(3))
    point = list(range(3, 12))
    workspace = list(range(12, 80))

    public_multiple = GENERATOR

    for bit in range(3):

        assert is_on_curve(public_multiple)

        translation = build_controlled_translation_11(
            public_multiple
        )

        qc.compose(
            translation,
            qubits=(
                [scalar[bit]]
                + point
                + workspace
            ),
            inplace=True
        )

        public_multiple = add(
            public_multiple,
            public_multiple
        )

    qc.metadata = {
        "operation": "toy_scalar_multiplication",
        "modulus": 11,
        "curve_order": 7,
        "scalar_width": 3,
        "point_width": 9,
        "workspace_qubits": 68,
        "generator": GENERATOR,
        "controlled_translations": 3,
        "canonical_inputs_required": True,
        "precomputed_lookup": False
    }

    return qc
