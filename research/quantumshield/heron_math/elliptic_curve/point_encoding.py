"""Canonical reversible point encoding over F17."""

from qiskit import QuantumCircuit

from research.quantumshield.heron_math.elliptic_curve.affine_curve import (
    is_on_curve,
)

POINT_WIDTH = 11
INFINITY_BIT = 10
COORDINATE_MASK = 31


def encode_point(point):

    if point is None:
        return 1 << INFINITY_BIT

    if not is_on_curve(point):
        raise ValueError("Invalid elliptic curve point.")

    x, y = point

    return x | (y << 5)


def decode_point(value):

    if not isinstance(value, int):
        raise ValueError("Encoding must be an integer.")

    if not 0 <= value < (1 << POINT_WIDTH):
        raise ValueError("Encoding outside register width.")

    infinity = (value >> INFINITY_BIT) & 1

    x = value & COORDINATE_MASK
    y = (value >> 5) & COORDINATE_MASK

    if infinity:

        if x != 0 or y != 0:
            raise ValueError("Noncanonical infinity encoding.")

        return None

    point = (x, y)

    if not is_on_curve(point):
        raise ValueError("Invalid affine point encoding.")

    return point


def build_point_preparation(point):

    value = encode_point(point)

    qc = QuantumCircuit(
        POINT_WIDTH,
        name="HERON_POINT_PREPARATION",
    )

    for bit in range(POINT_WIDTH):

        if (value >> bit) & 1:
            qc.x(bit)

    return qc


def build_controlled_point_xor(point):

    value = encode_point(point)

    qc = QuantumCircuit(
        POINT_WIDTH + 1,
        name="HERON_CONTROLLED_POINT_XOR",
    )

    control = POINT_WIDTH

    for bit in range(POINT_WIDTH):

        if (value >> bit) & 1:
            qc.cx(control, bit)

    return qc
