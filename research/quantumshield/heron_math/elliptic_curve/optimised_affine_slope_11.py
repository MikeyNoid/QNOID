"""Optimised coherent affine slope arithmetic over F11."""

from qiskit import QuantumCircuit

from research.quantumshield.heron_math.prime_field.optimised_inversion_11 import (
    build_optimised_inverse_11,
)

from research.quantumshield.heron_math.prime_field.optimised_multiplication_11 import (
    build_optimised_multiply_accumulate_11,
)


def build_optimised_affine_slope_11():
    """
    Reversible modular slope accumulation over F11.

    Registers:
        Numerator:    0-3
        Denominator:  4-7
        Accumulator:  8-11
        Reciprocal:   12-15
        Workspace:    16-35

    For nonzero denominator d:

        z -> (z + n * inverse(d)) mod 11

    A zero denominator contributes zero.

    All three data registers must contain valid
    field elements.

    Numerator and denominator are preserved.
    Reciprocal and workspace start at zero
    and are restored.
    """

    qc = QuantumCircuit(
        36,
        name="HERON_OPT_AFFINE_SLOPE_11"
    )

    numerator = list(range(4))
    denominator = list(range(4, 8))
    slope = list(range(8, 12))

    reciprocal = list(range(12, 16))
    workspace = list(range(16, 36))

    inversion = build_optimised_inverse_11()

    multiplication = (
        build_optimised_multiply_accumulate_11()
    )

    inverse_mapping = (
        denominator + reciprocal + workspace
    )

    multiply_mapping = (
        numerator
        + reciprocal
        + slope
        + workspace[:4]
    )

    # Compute reciprocal.

    qc.compose(
        inversion,
        qubits=inverse_mapping,
        inplace=True
    )

    # Accumulate numerator times reciprocal.

    qc.compose(
        multiplication,
        qubits=multiply_mapping,
        inplace=True
    )

    # Uncompute reciprocal.

    qc.compose(
        inversion.inverse(),
        qubits=inverse_mapping,
        inplace=True
    )

    qc.metadata = {
        "operation": "optimised_affine_slope",
        "modulus": 11,
        "data_qubits": 12,
        "workspace_qubits": 24,
        "inversion_exponent": 9,
        "zero_denominator_convention": "zero_contribution",
        "output_operation": "modular_accumulation",
        "preserves_inputs": True,
        "precomputed_lookup": False
    }

    return qc
