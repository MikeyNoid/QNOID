"""Exact order-19 Fourier reference for the F17 toy curve."""

import numpy as np

from qiskit import QuantumCircuit
from qiskit.circuit.library import UnitaryGate


GROUP_ORDER = 19
REGISTER_WIDTH = 5
REGISTER_DIMENSION = 32


def fourier_matrix_19(inverse=False):
    """
    Embed the exact 19-dimensional Fourier transform
    inside a 32-dimensional quantum register.

    States 19 through 31 remain unchanged.
    """

    indices = np.arange(
        GROUP_ORDER,
        dtype=np.float64,
    )

    sign = -1 if inverse else 1

    block = np.exp(
        sign
        * 2j
        * np.pi
        * np.outer(indices, indices)
        / GROUP_ORDER
    ) / np.sqrt(GROUP_ORDER)

    matrix = np.eye(
        REGISTER_DIMENSION,
        dtype=np.complex128,
    )

    matrix[
        :GROUP_ORDER,
        :GROUP_ORDER
    ] = block

    return matrix


def build_fourier_transform_19(inverse=False):

    name = (
        "HERON_IQFT19"
        if inverse
        else "HERON_QFT19"
    )

    qc = QuantumCircuit(
        REGISTER_WIDTH,
        name=name,
    )

    qc.append(
        UnitaryGate(
            fourier_matrix_19(inverse),
            label=name,
        ),
        list(range(REGISTER_WIDTH)),
    )

    qc.metadata = {
        "operation": "exact_fourier_reference",
        "field_modulus": 17,
        "group_order": 19,
        "register_width": 5,
        "register_dimension": 32,
        "unused_states": 13,
        "inverse": inverse,
        "native_hardware_compiled": False,
    }

    return qc
