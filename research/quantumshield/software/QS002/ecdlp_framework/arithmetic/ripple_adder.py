from qiskit.circuit.library import CDKMRippleCarryAdder


def build_ripple_adder(width):
    """
    Build a reversible fixed-width ripple-carry adder.

    Register A is preserved.
    Register B becomes (A+B) mod 2**width.
    The auxiliary workspace is restored to zero.
    """

    if not isinstance(width, int) or width < 1:
        raise ValueError("Width must be a positive integer.")

    return CDKMRippleCarryAdder(width, kind="fixed")


def build_inverse_ripple_adder(width):
    """Return the exact inverse of the reversible adder."""
    return build_ripple_adder(width).inverse()
