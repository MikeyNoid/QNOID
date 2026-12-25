
from qiskit import QuantumCircuit
from qiskit.circuit.library import MCXGate

from ..core.elliptic_curve import (
    point_add, point_multiply, validate_curve
)


def build_lookup_oracle(curve, max_register_bits=4):
    validate_curve(curve)

    width = (curve.order-1).bit_length()

    if width > max_register_bits:
        raise ValueError(
            f"Lookup oracle limited to {max_register_bits} bits; "
            f"curve requires {width}. Use reversible arithmetic."
        )

    output_bits = max(1, (curve.order-1).bit_length())
    input_bits = 2*width

    Q = point_multiply(
        curve.reference_private_key,
        curve.generator,
        curve
    )

    points = [
        point_multiply(k, curve.generator, curve)
        for k in range(curve.order)
    ]

    labels = {
        point: index
        for index, point in enumerate(
            [None] + sorted(p for p in points if p is not None)
        )
    }

    circuit = QuantumCircuit(input_bits+output_bits, name="EC_LOOKUP")

    for av in range(1 << width):
        for bv in range(1 << width):

            result = point_add(
                point_multiply(av, curve.generator, curve),
                point_multiply(bv, Q, curve),
                curve
            )

            label = labels[result]

            targets = [
                bit for bit in range(output_bits)
                if (label >> bit) & 1
            ]

            if not targets:
                continue

            zeros = []

            for bit in range(width):
                if not ((av >> bit) & 1):
                    zeros.append(bit)
                if not ((bv >> bit) & 1):
                    zeros.append(width+bit)

            for bit in zeros:
                circuit.x(bit)

            controls = list(range(input_bits))

            for bit in targets:
                circuit.append(
                    MCXGate(input_bits),
                    controls+[input_bits+bit]
                )

            for bit in reversed(zeros):
                circuit.x(bit)

    return circuit, {
        "input_width": width,
        "output_width": output_bits,
        "total_qubits": input_bits+output_bits,
        "oracle_type": "reversible lookup table"
    }
