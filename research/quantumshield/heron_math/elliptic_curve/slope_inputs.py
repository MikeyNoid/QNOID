"""Coherent slope numerator and denominator over F17."""

from qiskit import QuantumCircuit

from research.quantumshield.heron_math.prime_field.modular_addition import (
    build_modular_addition_17,
)

from research.quantumshield.heron_math.prime_field.modular_squaring import (
    build_modular_square_accumulate_17,
)


def build_slope_inputs_17():
    """
    Input registers:
        First point: 0-10
        Second point: 11-21
        Ordinary flag: 22
        Doubling flag: 23

    Output registers:
        Numerator: 24-28
        Denominator: 29-33

    Workspace: 34-62

    Classification flags must be consistent with
    valid canonical input points.

    Output registers are XOR targets.
    All workspace must start at zero.
    """

    qc = QuantumCircuit(
        63,
        name="HERON_SLOPE_INPUTS",
    )

    x1 = list(range(5))
    y1 = list(range(5, 10))

    x2 = list(range(11, 16))
    y2 = list(range(16, 21))

    ordinary = 22
    doubling = 23

    numerator = list(range(24, 29))
    denominator = list(range(29, 34))

    temp_n = list(range(34, 39))
    temp_d = list(range(39, 44))

    squared = list(range(44, 49))
    constant = list(range(49, 54))

    workspace = list(range(54, 63))

    adder = build_modular_addition_17()
    subtract = adder.inverse()

    square = build_modular_square_accumulate_17()

    # Ordinary addition:
    # n = y2 - y1
    # d = x2 - x1

    ordinary_compute = QuantumCircuit(63)

    for i in range(5):

        ordinary_compute.cx(
            y2[i], temp_n[i]
        )

        ordinary_compute.cx(
            x2[i], temp_d[i]
        )

    ordinary_compute.compose(
        subtract,
        qubits=y1 + temp_n + workspace[:4],
        inplace=True,
    )

    ordinary_compute.compose(
        subtract,
        qubits=x1 + temp_d + workspace[:4],
        inplace=True,
    )

    qc.compose(
        ordinary_compute,
        inplace=True,
    )

    for i in range(5):

        qc.ccx(
            ordinary,
            temp_n[i],
            numerator[i],
        )

        qc.ccx(
            ordinary,
            temp_d[i],
            denominator[i],
        )

    qc.compose(
        ordinary_compute.inverse(),
        inplace=True,
    )

    # Doubling:
    # n = 3*x1^2 + 2
    # d = 2*y1

    doubling_compute = QuantumCircuit(63)

    doubling_compute.compose(
        square,
        qubits=x1 + squared + workspace,
        inplace=True,
    )

    for _ in range(3):

        doubling_compute.compose(
            adder,
            qubits=squared + temp_n + workspace[:4],
            inplace=True,
        )

    # Prepare field constant 2.
    doubling_compute.x(constant[1])

    doubling_compute.compose(
        adder,
        qubits=constant + temp_n + workspace[:4],
        inplace=True,
    )

    doubling_compute.x(constant[1])

    for _ in range(2):

        doubling_compute.compose(
            adder,
            qubits=y1 + temp_d + workspace[:4],
            inplace=True,
        )

    qc.compose(
        doubling_compute,
        inplace=True,
    )

    for i in range(5):

        qc.ccx(
            doubling,
            temp_n[i],
            numerator[i],
        )

        qc.ccx(
            doubling,
            temp_d[i],
            denominator[i],
        )

    qc.compose(
        doubling_compute.inverse(),
        inplace=True,
    )

    qc.metadata = {
        "operation": "reversible_slope_inputs",
        "modulus": 17,
        "input_qubits": 24,
        "output_qubits": 10,
        "workspace_qubits": 29,
        "precomputed_lookup": False,
    }

    return qc
