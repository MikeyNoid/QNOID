"""Coherent reversible affine coordinate arithmetic over F11."""

from qiskit import QuantumCircuit

from research.quantumshield.heron_math.prime_field.modular_addition_11 import (
    build_modular_addition_11,
)

from research.quantumshield.heron_math.prime_field.modular_squaring_11 import (
    build_modular_square_accumulate_11,
)

from research.quantumshield.heron_math.prime_field.optimised_multiplication_11 import (
    build_optimised_multiply_accumulate_11,
)


def build_affine_coordinates_11():
    """
    Calculate reversible affine coordinates over F11.

    Registers:
        x1:          0-3
        y1:          4-7
        x2:          8-11
        Slope:       12-15
        Result x:    16-19
        Result y:    20-23
        Difference:  24-27
        Workspace:   28-35

    With zero initial result registers:

        x3 = slope^2 - x1 - x2 mod 11
        y3 = slope*(x1-x3) - y1 mod 11

    For general valid initial result registers zx, zy:

        X = zx + slope^2 - x1 - x2 mod 11
        Y = zy + slope*(x1-X) - y1 mod 11

    All field registers must contain valid field elements.

    Input coordinates and slope are preserved.
    Temporary difference and workspace must start at zero
    and are restored.

    Exceptional point handling belongs to the caller.
    """

    qc = QuantumCircuit(
        36,
        name="HERON_AFFINE_COORDINATES_11"
    )

    x1 = list(range(4))
    y1 = list(range(4, 8))
    x2 = list(range(8, 12))
    slope = list(range(12, 16))

    x3 = list(range(16, 20))
    y3 = list(range(20, 24))

    difference = list(range(24, 28))
    workspace = list(range(28, 36))

    adder = build_modular_addition_11()
    subtract = adder.inverse()

    square = build_modular_square_accumulate_11()

    multiply = (
        build_optimised_multiply_accumulate_11()
    )

    # Calculate x3 = slope^2 - x1 - x2.

    qc.compose(
        square,
        qubits=slope + x3 + workspace,
        inplace=True
    )

    qc.compose(
        subtract,
        qubits=x1 + x3 + workspace[:4],
        inplace=True
    )

    qc.compose(
        subtract,
        qubits=x2 + x3 + workspace[:4],
        inplace=True
    )

    # Prepare difference = x1 - x3.

    for i in range(4):

        qc.cx(x1[i], difference[i])

    qc.compose(
        subtract,
        qubits=x3 + difference + workspace[:4],
        inplace=True
    )

    # Calculate y3 = slope * difference - y1.

    qc.compose(
        multiply,
        qubits=(
            slope
            + difference
            + y3
            + workspace[:4]
        ),
        inplace=True
    )

    qc.compose(
        subtract,
        qubits=y1 + y3 + workspace[:4],
        inplace=True
    )

    # Restore difference to x1.

    qc.compose(
        adder,
        qubits=x3 + difference + workspace[:4],
        inplace=True
    )

    # Uncompute temporary difference.

    for i in reversed(range(4)):

        qc.cx(x1[i], difference[i])

    qc.metadata = {
        "operation": "reversible_affine_coordinates",
        "modulus": 11,
        "input_qubits": 16,
        "output_qubits": 8,
        "workspace_qubits": 12,
        "zero_initial_outputs_required_for_point_result": True,
        "preserves_inputs": True,
        "precomputed_lookup": False
    }

    return qc
