"""Exact order-7 Fourier reference for the F11 educational curve."""

import numpy as np

from qiskit import QuantumCircuit
from qiskit.circuit.library import UnitaryGate


GROUP_ORDER = 7
REGISTER_WIDTH = 3
REGISTER_DIMENSION = 8


def fourier_matrix_7(inverse=False):
    """
    Embed the exact seven-dimensional Fourier transform
    inside an eight-dimensional quantum register.

    Computational states 0 through 6 form the active
    Fourier subspace. State 7 remains unchanged.

    Exactness refers to the mathematical definition.
    Matrix entries are represented in floating-point form.
    """

    indices = np.arange(
        GROUP_ORDER,
        dtype=np.float64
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
        dtype=np.complex128
    )

    matrix[
        :GROUP_ORDER,
        :GROUP_ORDER
    ] = block

    return matrix


def build_fourier_transform_7(inverse=False):
    """
    Construct the exact embedded Fourier reference circuit.

    The UnitaryGate is an abstract mathematical operation,
    not a single native IBM Heron hardware instruction.
    """

    name = (
        "HERON_IQFT7"
        if inverse
        else "HERON_QFT7"
    )

    qc = QuantumCircuit(
        REGISTER_WIDTH,
        name=name
    )

    qc.append(
        UnitaryGate(
            fourier_matrix_7(inverse),
            label=name
        ),
        list(range(REGISTER_WIDTH))
    )

    qc.metadata = {
        "operation": "exact_fourier_reference",
        "field_modulus": 11,
        "group_order": 7,
        "register_width": 3,
        "register_dimension": 8,
        "unused_states": 1,
        "inverse": inverse,
        "native_hardware_compiled": False
    }

    return qc
