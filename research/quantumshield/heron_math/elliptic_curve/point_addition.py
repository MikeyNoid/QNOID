"""Complete reversible affine point addition over F17."""

from qiskit import QuantumCircuit

from research.quantumshield.heron_math.elliptic_curve.point_classification import (
    build_point_classification_17,
)

from research.quantumshield.heron_math.elliptic_curve.slope_inputs import (
    build_slope_inputs_17,
)

from research.quantumshield.heron_math.elliptic_curve.optimised_affine_slope import (
    build_optimised_affine_slope_17,
)

from research.quantumshield.heron_math.elliptic_curve.affine_coordinates import (
    build_affine_coordinates_17,
)


def build_point_addition_17():
    """
    |P,Q,Z,0> -> |P,Q,Z XOR encode(P+Q),0>

    P and Q must be valid canonical curve points.
    Z is an arbitrary 11-bit XOR output register.

    All workspace starts at zero and is restored.
    """

    qc = QuantumCircuit(
        98,
        name="HERON_COMPLETE_POINT_ADDITION",
    )

    first = list(range(11))
    second = list(range(11, 22))

    output = list(range(22, 33))

    flags = list(range(33, 39))

    ordinary = flags[0]
    doubling = flags[1]
    opposite = flags[2]
    first_infinity = flags[3]
    second_infinity = flags[4]
    both_infinity = flags[5]

    numerator = list(range(39, 44))
    denominator = list(range(44, 49))

    slope = list(range(49, 54))

    result_x = list(range(54, 59))
    result_y = list(range(59, 64))

    # Shared clean workspace across all components.
    workspace = list(range(64, 98))

    classification = build_point_classification_17()

    slope_inputs = build_slope_inputs_17()

    slope_arithmetic = build_optimised_affine_slope_17()

    coordinates = build_affine_coordinates_17()

    compute = QuantumCircuit(98)

    # Classify the two input points.
    compute.compose(
        classification,
        qubits=(
            first
            + second
            + flags
            + workspace[:10]
        ),
        inplace=True,
    )

    # Calculate numerator and denominator.
    compute.compose(
        slope_inputs,
        qubits=(
            first
            + second
            + [ordinary, doubling]
            + numerator
            + denominator
            + workspace[:29]
        ),
        inplace=True,
    )

    # Calculate the slope.
    compute.compose(
        slope_arithmetic,
        qubits=(
            numerator
            + denominator
            + slope
            + workspace
        ),
        inplace=True,
    )

    # Calculate candidate finite coordinates.
    compute.compose(
        coordinates,
        qubits=(
            first[:5]
            + first[5:10]
            + second[:5]
            + slope
            + result_x
            + result_y
            + workspace[:14]
        ),
        inplace=True,
    )

    qc.compose(
        compute,
        inplace=True,
    )

    # Select finite arithmetic results for ordinary
    # addition and doubling.

    finite_result = result_x + result_y

    for flag in (ordinary, doubling):

        for i in range(10):

            qc.ccx(
                flag,
                finite_result[i],
                output[i],
            )

    # Opposite points produce canonical infinity.
    qc.cx(
        opposite,
        output[10],
    )

    # Infinity + finite point = finite point.
    for i in range(11):

        qc.ccx(
            first_infinity,
            second[i],
            output[i],
        )

        qc.ccx(
            second_infinity,
            first[i],
            output[i],
        )

    # Infinity + infinity = infinity.
    qc.cx(
        both_infinity,
        output[10],
    )

    # Uncompute every intermediate register.
    qc.compose(
        compute.inverse(),
        inplace=True,
    )

    qc.metadata = {
        "operation": "complete_reversible_point_addition",
        "modulus": 17,
        "curve_order": 19,
        "input_qubits": 22,
        "output_qubits": 11,
        "workspace_qubits": 65,
        "precomputed_lookup": False,
        "canonical_inputs_required": True,
    }

    return qc
