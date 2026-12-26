"""Reversible affine coordinate calculation over F17."""

from qiskit import QuantumCircuit

from research.quantumshield.heron_math.prime_field.modular_addition import (
    build_modular_addition_17,
)

from research.quantumshield.heron_math.prime_field.modular_squaring import (
    build_modular_square_accumulate_17,
)

from research.quantumshield.heron_math.prime_field.optimised_multiplication import (
    build_optimised_multiply_accumulate_17,
)


def build_affine_coordinates_17():
    """
    Calculate affine output coordinates using a supplied slope.

    Inputs:
        x1, y1, x2, slope

    Outputs:
        x3, y3

    Output and workspace registers must initially be zero.
    Exceptional point selection belongs to the caller.
    """

    qc = QuantumCircuit(
        44,
        name="HERON_AFFINE_COORDINATES",
    )

    x1 = list(range(5))
    y1 = list(range(5, 10))
    x2 = list(range(10, 15))
    slope = list(range(15, 20))

    x3 = list(range(20, 25))
    y3 = list(range(25, 30))

    difference = list(range(30, 35))
    workspace = list(range(35, 44))

    adder = build_modular_addition_17()
    subtract = adder.inverse()

    square = build_modular_square_accumulate_17()

    multiply = (
        build_optimised_multiply_accumulate_17()
    )

    # x3 = slope^2
    qc.compose(
        square,
        qubits=slope + x3 + workspace,
        inplace=True,
    )

    # x3 = slope^2 - x1 - x2
    qc.compose(
        subtract,
        qubits=x1 + x3 + workspace[:4],
        inplace=True,
    )

    qc.compose(
        subtract,
        qubits=x2 + x3 + workspace[:4],
        inplace=True,
    )

    # Compute difference = x1 - x3.
    for i in range(5):
        qc.cx(x1[i], difference[i])

    qc.compose(
        subtract,
        qubits=x3 + difference + workspace[:4],
        inplace=True,
    )

    # y3 = slope * difference
    qc.compose(
        multiply,
        qubits=(
            slope
            + difference
            + y3
            + workspace[:4]
        ),
        inplace=True,
    )

    # y3 = slope * difference - y1
    qc.compose(
        subtract,
        qubits=y1 + y3 + workspace[:4],
        inplace=True,
    )

    # Restore difference register.
    qc.compose(
        adder,
        qubits=x3 + difference + workspace[:4],
        inplace=True,
    )

    for i in reversed(range(5)):
        qc.cx(x1[i], difference[i])

    qc.metadata = {
        "operation": "affine_coordinate_calculation",
        "modulus": 17,
        "input_qubits": 20,
        "output_qubits": 10,
        "workspace_qubits": 14,
        "precomputed_lookup": False,
    }

    return qc
