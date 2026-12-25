from qiskit.circuit.library import ModularAdderGate

def build_modular_adder(width):
    """Return reversible addition modulo 2**width."""
    if width < 1:
        raise ValueError("Width must be positive.")

    return ModularAdderGate(width)

def build_modular_subtractor(width):
    """Return the exact inverse of the modular adder."""
    return build_modular_adder(width).inverse()
