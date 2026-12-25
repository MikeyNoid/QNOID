from qiskit import QuantumCircuit
from qiskit.circuit.library import MCXGate


def _is_prime(p):
    if p < 3:
        return False

    if p % 2 == 0:
        return p == 2

    divisor = 3

    while divisor * divisor <= p:
        if p % divisor == 0:
            return False
        divisor += 2

    return True


def build_prime_modular_sum_oracle(p):
    """
    Build an XOR-based reversible modular-sum oracle.

    |a>|b>|y> -> |a>|b>|y XOR ((a+b) mod p)>

    Valid input values are 0 <= a,b < p.
    The output register has the same width as the inputs.

    The oracle is its own inverse.
    """

    if not _is_prime(p):
        raise ValueError("Modulus must be prime.")

    width = (p - 1).bit_length()
    input_bits = 2 * width
    output_bits = width

    circuit = QuantumCircuit(
        input_bits + output_bits,
        name=f"PRIME_MOD_SUM_{p}"
    )

    controls = list(range(input_bits))

    for a in range(p):
        for b in range(p):
            result = (a + b) % p

            zeros = []

            for bit in range(width):
                if not ((a >> bit) & 1):
                    zeros.append(bit)

                if not ((b >> bit) & 1):
                    zeros.append(width + bit)

            for control in zeros:
                circuit.x(control)

            for bit in range(output_bits):
                if (result >> bit) & 1:
                    circuit.append(
                        MCXGate(input_bits),
                        controls + [input_bits + bit]
                    )

            for control in reversed(zeros):
                circuit.x(control)

    return circuit, {
        "modulus": p,
        "register_width": width,
        "input_registers": 2,
        "output_registers": 1,
        "total_qubits": 3 * width,
        "valid_input_pairs": p * p,
        "operation": "y XOR ((a+b) mod p)",
        "oracle_is_self_inverse": True,
        "implementation": "controlled lookup"
    }
