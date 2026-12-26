"""Reversible multiply-accumulate over the prime field F17."""

from qiskit import QuantumCircuit

from research.quantumshield.heron_math.prime_field.modular_addition import (
    build_modular_addition_17,
)


def append_controlled_adder(qc, adder, mapping, control, subtract=False):
    """Apply an additional control to each reversible Boolean gate."""

    instructions = list(adder.data)

    if subtract:
        instructions.reverse()

    for item in instructions:
        operation = item.operation

        qubits = [
            mapping[adder.find_bit(q).index]
            for q in item.qubits
        ]

        name = operation.name

        if name == "x":
            qc.cx(control, qubits[0])

        elif name == "cx":
            qc.ccx(control, qubits[0], qubits[1])

        elif name == "ccx" or name.startswith("mcx"):
            if operation.ctrl_state != (
                (1 << operation.num_ctrl_qubits) - 1
            ):
                raise ValueError("Open controls are unsupported.")

            qc.mcx(
                [control] + qubits[:-1],
                qubits[-1],
            )

        else:
            raise ValueError(
                f"Unsupported arithmetic gate: {name}"
            )


def build_modular_multiply_accumulate_17():
    """
    For valid field elements a,b,z:

    |a,b,z,0000> -> |a,b,(z+a*b)%17,0000>
    """

    qc = QuantumCircuit(
        19,
        name="HERON_MODMUL_ACC_17",
    )

    a = list(range(5))
    b = list(range(5, 10))
    z = list(range(10, 15))
    workspace = list(range(15, 19))

    adder = build_modular_addition_17()

    mapping = a + z + workspace

    for bit in range(4):
        for _ in range(1 << bit):
            append_controlled_adder(
                qc,
                adder,
                mapping,
                b[bit],
            )

    # 16 is equivalent to -1 modulo 17.
    append_controlled_adder(
        qc,
        adder,
        mapping,
        b[4],
        subtract=True,
    )

    qc.metadata = {
        "operation": "prime_field_multiply_accumulate",
        "modulus": 17,
        "data_width": 5,
        "workspace_qubits": 4,
        "controlled_additions": 15,
        "controlled_subtractions": 1,
        "preserves_inputs": True,
        "precomputed_lookup": False,
    }

    return qc
