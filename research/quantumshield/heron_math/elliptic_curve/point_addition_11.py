"""Complete reversible affine point addition over F11."""

from qiskit import QuantumCircuit

from research.quantumshield.heron_math.elliptic_curve.point_classification_11 import (
    build_point_classification_11,
)

from research.quantumshield.heron_math.elliptic_curve.slope_inputs_11 import (
    build_slope_inputs_11,
)

from research.quantumshield.heron_math.elliptic_curve.optimised_affine_slope_11 import (
    build_optimised_affine_slope_11,
)

from research.quantumshield.heron_math.elliptic_curve.affine_coordinates_11 import (
    build_affine_coordinates_11,
)


def build_point_addition_11():
    """
    Complete reversible point addition over F11.

    Curve:
        y^2 = x^3 + 2*x + 7 mod 11

    Curve order: 7

    Transformation:
        |P,Q,Z,0> -> |P,Q,Z XOR encode(P+Q),0>

    P and Q must be valid canonical curve points.
    Z is an arbitrary 9-bit XOR output register.

    Registers:
        First point:       0-8
        Second point:      9-17
        Output point:      18-26
        Classification:    27-32
        Numerator:         33-36
        Denominator:       37-40
        Slope:             41-44
        Result x:          45-48
        Result y:          49-52
        Shared workspace:  53-76

    All workspace starts at zero and is restored.

    Handles ordinary addition, doubling, opposite
    points and all infinity cases.

    No precomputed point lookup arithmetic is used.
    """

    qc = QuantumCircuit(
        77,
        name="HERON_COMPLETE_POINT_ADDITION_11"
    )

    first = list(range(9))
    second = list(range(9, 18))
    output = list(range(18, 27))

    flags = list(range(27, 33))

    ordinary = flags[0]
    doubling = flags[1]
    opposite = flags[2]

    first_infinity = flags[3]
    second_infinity = flags[4]
    both_infinity = flags[5]

    numerator = list(range(33, 37))
    denominator = list(range(37, 41))

    slope = list(range(41, 45))

    result_x = list(range(45, 49))
    result_y = list(range(49, 53))

    workspace = list(range(53, 77))

    classification = build_point_classification_11()
    slope_inputs = build_slope_inputs_11()
    slope_arithmetic = build_optimised_affine_slope_11()
    coordinates = build_affine_coordinates_11()

    compute = QuantumCircuit(77)

    # Classify canonical input points.

    compute.compose(
        classification,
        qubits=(
            first
            + second
            + flags
            + workspace[:8]
        ),
        inplace=True
    )

    # Calculate slope numerator and denominator.

    compute.compose(
        slope_inputs,
        qubits=(
            first
            + second
            + [ordinary, doubling]
            + numerator
            + denominator
            + workspace
        ),
        inplace=True
    )

    # Calculate the affine slope.

    compute.compose(
        slope_arithmetic,
        qubits=(
            numerator
            + denominator
            + slope
            + workspace
        ),
        inplace=True
    )

    # Calculate candidate finite coordinates.

    compute.compose(
        coordinates,
        qubits=(
            first[:4]
            + first[4:8]
            + second[:4]
            + slope
            + result_x
            + result_y
            + workspace[:12]
        ),
        inplace=True
    )

    qc.compose(compute, inplace=True)

    # Ordinary addition and doubling.

    finite_result = result_x + result_y

    for flag in (ordinary, doubling):
        for i in range(8):
            qc.ccx(
                flag,
                finite_result[i],
                output[i]
            )

    # Opposite points produce infinity.

    qc.cx(opposite, output[8])

    # Infinity plus a finite point.

    for i in range(9):
        qc.ccx(
            first_infinity,
            second[i],
            output[i]
        )

        qc.ccx(
            second_infinity,
            first[i],
            output[i]
        )

    # Infinity plus infinity.

    qc.cx(both_infinity, output[8])

    # Restore all intermediate registers.

    qc.compose(
        compute.inverse(),
        inplace=True
    )

    qc.metadata = {
        "operation": "complete_reversible_point_addition",
        "modulus": 11,
        "curve_order": 7,
        "input_qubits": 18,
        "output_qubits": 9,
        "workspace_qubits": 50,
        "shared_arithmetic_workspace": 24,
        "output_operation": "bitwise_xor",
        "canonical_inputs_required": True,
        "precomputed_lookup": False
    }

    return qc
