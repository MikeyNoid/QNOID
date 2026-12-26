"""Resource-reduced affine slope arithmetic over F17."""

from qiskit import QuantumCircuit

from research.quantumshield.heron_math.prime_field.optimised_inversion import (
    build_optimised_inverse_17,
)

from research.quantumshield.heron_math.prime_field.optimised_multiplication import (
    build_optimised_multiply_accumulate_17,
)


def build_optimised_affine_slope_17():

    qc = QuantumCircuit(
        49,
        name="HERON_OPTIMISED_AFFINE_SLOPE",
    )

    numerator = list(range(5))
    denominator = list(range(5, 10))
    accumulator = list(range(10, 15))

    reciprocal = list(range(15, 20))
    workspace = list(range(20, 49))

    inversion = build_optimised_inverse_17()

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
        "operation": "optimised_affine_slope",
        "modulus": 17,
        "data_qubits": 15,
        "workspace_qubits": 34,
        "zero_denominator": "zero_contribution",
        "precomputed_lookup": False,
    }

    return qc
