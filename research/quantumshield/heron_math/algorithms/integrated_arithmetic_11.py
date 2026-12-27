"""Integrated coherent arithmetic on the educational F11 curve."""

from qiskit import QuantumCircuit

from research.quantumshield.heron_math.algorithms.register_preparation_7 import (
    build_uniform_register_7,
)

from research.quantumshield.heron_math.elliptic_curve.point_encoding_11 import (
    build_point_preparation_11,
)

from research.quantumshield.heron_math.elliptic_curve.scalar_multiplication_11 import (
    build_scalar_multiplication_11,
)


def build_integrated_arithmetic_11():
    """
    Prepare coherent fixed-generator arithmetic on the F11 curve.

    Curve:
        y^2 = x^3 + 2*x + 7 mod 11

    Generator:
        G = (6, 2), order 7

    Registers:
        Scalar:    0-2
        Point:     3-11
        Workspace: 12-79

    All registers initially start at zero.

    The output contains seven equally weighted coherent
    scalar-point components, with clean arithmetic workspace.

    This is an educational arithmetic reference, not a
    complete discrete-log recovery algorithm.

    Native hardware compilation and execution are separate
    research stages.
    """

    qc = QuantumCircuit(
        80,
        name="HERON_F11_INTEGRATED_ARITHMETIC"
    )

    scalar = list(range(3))
    point = list(range(3, 12))
    workspace = list(range(12, 80))

    qc.compose(
        build_uniform_register_7(),
        qubits=scalar,
        inplace=True
    )

    qc.compose(
        build_point_preparation_11(None),
        qubits=point,
        inplace=True
    )

    qc.compose(
        build_scalar_multiplication_11(),
        qubits=scalar + point + workspace,
        inplace=True
    )

    qc.metadata = {
        "operation": "integrated_educational_arithmetic",
        "field_modulus": 11,
        "group_order": 7,
        "scalar_width": 3,
        "point_width": 9,
        "workspace_qubits": 68,
        "native_hardware_compiled": False
    }

    return qc


def build_integrated_arithmetic_inverse_11():
    """Return the inverse of the complete integrated circuit."""

    return build_integrated_arithmetic_11().inverse()
