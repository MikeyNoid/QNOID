"""Exact uniform quantum register preparation over seven states."""

from qiskit import QuantumCircuit

from research.quantumshield.heron_math.algorithms.fourier_transform_7 import (
    build_fourier_transform_7,
)


def build_uniform_register_7():
    """
    Prepare an equal coherent superposition of states 0 through 6.

    The three-qubit input register must start in state zero.
    Each active state receives amplitude 1/sqrt(7).
    Computational state 7 receives zero amplitude.

    Preparation uses the exact embedded order-7 Fourier
    reference transformation.
    """

    qc = QuantumCircuit(
        3,
        name="HERON_UNIFORM_REGISTER_7"
    )

    qc.compose(
        build_fourier_transform_7(),
        inplace=True
    )

    qc.metadata = {
        "operation": "uniform_group_register",
        "field_modulus": 11,
        "group_order": 7,
        "register_width": 3,
        "active_states": 7,
        "unused_states": 1,
        "native_hardware_compiled": False
    }

    return qc


def build_uniform_register_unprepare_7():
    """Return the inverse of exact uniform register preparation."""

    return build_uniform_register_7().inverse()
