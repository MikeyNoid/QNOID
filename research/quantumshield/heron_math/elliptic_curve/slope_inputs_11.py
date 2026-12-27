"""Coherent reversible slope numerator and denominator over F11."""

from qiskit import QuantumCircuit

from research.quantumshield.heron_math.prime_field.modular_addition_11 import (
    build_modular_addition_11,
)

from research.quantumshield.heron_math.prime_field.modular_doubling_11 import (
    build_modular_doubling_11,
)

from research.quantumshield.heron_math.prime_field.modular_squaring_11 import (
    build_modular_square_accumulate_11,
)


def build_slope_inputs_11():
    """
    Calculate reversible affine slope inputs over F11.

    Registers:
        First point:   0-8
        Second point:  9-17
        Ordinary flag: 18
        Doubling flag: 19
        Numerator:     20-23
        Denominator:   24-27
        Workspace:     28-51

    Output registers are XOR targets.

    Canonical input points and consistent classification
    flags are required.

    All workspace must start at zero and is restored.

    Exceptional point pairs contribute zero.
    """

    qc = QuantumCircuit(
        52,
        name="HERON_SLOPE_INPUTS_11"
    )

    x1 = list(range(4))
    y1 = list(range(4, 8))

    x2 = list(range(9, 13))
    y2 = list(range(13, 17))

    ordinary = 18
    doubling = 19

    numerator = list(range(20, 24))
    denominator = list(range(24, 28))

    temp_n = list(range(28, 32))
    temp_d = list(range(32, 36))

    squared = list(range(36, 40))
    constant = list(range(40, 44))

    workspace = list(range(44, 52))

    adder = build_modular_addition_11()
    subtract = adder.inverse()

    doubler = build_modular_doubling_11()

    square = build_modular_square_accumulate_11()

    # Ordinary addition:
    # n = y2 - y1
    # d = x2 - x1

    ordinary_compute = QuantumCircuit(52)

    for i in range(4):

        ordinary_compute.cx(
            y2[i], temp_n[i]
        )

        ordinary_compute.cx(
            x2[i], temp_d[i]
        )

    ordinary_compute.compose(
        subtract,
        qubits=y1 + temp_n + workspace[:4],
        inplace=True
    )

    ordinary_compute.compose(
        subtract,
        qubits=x1 + temp_d + workspace[:4],
        inplace=True
    )

    qc.compose(
        ordinary_compute,
        inplace=True
    )

    for i in range(4):

        qc.ccx(
            ordinary, temp_n[i], numerator[i]
        )

        qc.ccx(
            ordinary, temp_d[i], denominator[i]
        )

    qc.compose(
        ordinary_compute.inverse(),
        inplace=True
    )

    # Point doubling:
    # n = 3*x1^2 + 2
    # d = 2*y1

    doubling_compute = QuantumCircuit(52)

    doubling_compute.compose(
        square,
        qubits=x1 + squared + workspace,
        inplace=True
    )

    # Copy x1^2 into the temporary numerator.

    for i in range(4):

        doubling_compute.cx(
            squared[i], temp_n[i]
        )

    # Calculate 2*x1^2.

    doubling_compute.compose(
        doubler,
        qubits=temp_n + workspace[:2],
        inplace=True
    )

    # Calculate 3*x1^2.

    doubling_compute.compose(
        adder,
        qubits=squared + temp_n + workspace[:4],
        inplace=True
    )

    # Add curve coefficient a = 2.

    doubling_compute.x(constant[1])

    doubling_compute.compose(
        adder,
        qubits=constant + temp_n + workspace[:4],
        inplace=True
    )

    doubling_compute.x(constant[1])

    # Calculate 2*y1.

    for i in range(4):

        doubling_compute.cx(
            y1[i], temp_d[i]
        )

    doubling_compute.compose(
        doubler,
        qubits=temp_d + workspace[:2],
        inplace=True
    )

    qc.compose(
        doubling_compute,
        inplace=True
    )

    for i in range(4):

        qc.ccx(
            doubling, temp_n[i], numerator[i]
        )

        qc.ccx(
            doubling, temp_d[i], denominator[i]
        )

    qc.compose(
        doubling_compute.inverse(),
        inplace=True
    )

    qc.metadata = {
        "operation": "reversible_slope_inputs",
        "modulus": 11,
        "curve_coefficient_a": 2,
        "input_qubits": 20,
        "output_qubits": 8,
        "workspace_qubits": 24,
        "dedicated_modular_doubling": True,
        "canonical_inputs_required": True,
        "consistent_classification_required": True,
        "precomputed_lookup": False
    }

    return qc
