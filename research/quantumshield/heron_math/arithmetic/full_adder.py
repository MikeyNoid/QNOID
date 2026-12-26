"""Reversible full-adder with preserved input registers."""

from qiskit import QuantumCircuit


def build_full_adder():
    """
    |a,b,c,s,t> ->
    |a,b,c,s XOR sum,t XOR carry>
    """

    qc = QuantumCircuit(5, name="HERON_FULL_ADDER")

    a, b, carry_in, sum_out, carry_out = range(5)

    qc.ccx(a, b, carry_out)

    qc.cx(a, b)
    qc.ccx(b, carry_in, carry_out)

    qc.cx(b, sum_out)
    qc.cx(carry_in, sum_out)

    qc.cx(a, b)

    qc.metadata = {
        "operation": "reversible_full_adder",
        "input_qubits": 3,
        "output_qubits": 2,
        "workspace_qubits": 0,
        "preserves_inputs": True,
        "precomputed_lookup": False,
    }

    return qc
