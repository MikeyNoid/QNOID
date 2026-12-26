"""Reversible scalar multiplication on the F17 research curve."""

from qiskit import QuantumCircuit

from research.quantumshield.heron_math.elliptic_curve.affine_curve import (
    GENERATOR,
    add,
    is_on_curve,
)

from research.quantumshield.heron_math.elliptic_curve.controlled_translation import (
    build_controlled_translation_17,
)


def build_scalar_multiplication_17():
    """
    Five-bit scalar multiplication by the fixed toy generator.

    |k,P,0> -> |k,P+kG,0>

    Registers:
        Scalar: 0-4
        Point: 5-15
        Shared workspace: 16-102

    Input point must be canonical.
    Workspace starts at zero and is restored.
    """

    qc = QuantumCircuit(
        103,
        name="HERON_SCALAR_MULTIPLICATION_F17",
    )

    scalar = list(range(5))
    point = list(range(5, 16))
    workspace = list(range(16, 103))

    public_multiple = GENERATOR

    for bit in range(5):

        translation = build_controlled_translation_17(
            public_multiple
        )

        qc.compose(
            translation,
            qubits=(
                [scalar[bit]]
                + point
                + workspace
            ),
            inplace=True,
        )

        public_multiple = add(
            public_multiple,
            public_multiple,
        )

    qc.metadata = {
        "operation": "toy_scalar_multiplication",
        "modulus": 17,
        "curve_order": 19,
        "scalar_width": 5,
        "point_width": 11,
        "workspace_qubits": 87,
        "generator": GENERATOR,
        "controlled_translations": 5,
        "precomputed_lookup": False,
    }

    return qc
