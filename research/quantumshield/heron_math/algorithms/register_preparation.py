"""Exact uniform quantum register preparation over 19 states."""

from qiskit import QuantumCircuit

from research.quantumshield.heron_math.algorithms.fourier_transform import (
    build_fourier_transform_19,
)


def build_uniform_register_19():
    """
    Prepare an equal superposition of states 0 through 18.

    Input register must start in the zero state.
    States 19 through 31 receive zero amplitude.
    """

    qc = QuantumCircuit(
        5,
        name="HERON_UNIFORM_REGISTER_19",
    )

    qc.compose(
        build_fourier_transform_19(),
        inplace=True,
    )

    qc.metadata = {
        "operation": "uniform_group_register",
        "field_modulus": 17,
        "group_order": 19,
        "register_width": 5,
        "active_states": 19,
        "unused_states": 13,
        "native_hardware_compiled": False,
    }

    return qc


def build_uniform_register_unprepare_19():

    return build_uniform_register_19().inverse()
