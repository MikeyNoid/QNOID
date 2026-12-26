"""Reversible affine slope arithmetic over F17."""

from qiskit import QuantumCircuit

from research.quantumshield.heron_math.prime_field.modular_inversion import (
    build_modular_inverse_17,
)

from research.quantumshield.heron_math.prime_field.optimised_multiplication import (
    build_optimised_multiply_accumulate_17,
)


def build_affine_slope_accumulate_17():
    """
    |n,d,z,0> -> |n,d,z+n/d mod 17,0>

    Inputs n,d,z are field elements.
    Zero denominator maps to zero contribution.
    Exceptional point handling belongs to the caller.
    """

    qc = QuantumCircuit(
        54,
        name="HERON_AFFINE_SLOPE_17",
    )

    numerator = list(range(5))
    denominator = list(range(5, 10))
    accumulator = list(range(10, 15))

    reciprocal = list(range(15, 20))
    workspace = list(range(20, 54))

    inversion = build_modular_inverse_17()

    multiply = (
        build_optimised_multiply_accumulate_17()
    )

    inversion_mapping = (
        denominator + reciprocal + workspace
    )

    multiplication_mapping = (
        numerator
        + reciprocal
        + accumulator
        + workspace[:4]
    )

    qc.compose(
        inversion,
        qubits=inversion_mapping,
        inplace=True,
    )

    qc.compose(
        multiply,
        qubits=multiplication_mapping,
        inplace=True,
    )

    qc.compose(
        inversion.inverse(),
        qubits=inversion_mapping,
        inplace=True,
    )

    qc.metadata = {
        "operation": "affine_slope_accumulate",
        "modulus": 17,
        "data_qubits": 15,
        "workspace_qubits": 39,
        "zero_denominator": "zero_contribution",
        "precomputed_lookup": False,
    }

    return qc
