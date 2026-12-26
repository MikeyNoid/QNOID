"""Validated relative-phase compute/uncompute candidates."""

from qiskit import QuantumCircuit
from qiskit.circuit.library import RCCXGate
from qiskit.quantum_info import Statevector


def build_and_chain(num_controls, relative_phase=False):
    """Build a clean-workspace reversible AND chain.

    Controls are preserved. The target is XORed with their conjunction.
    All intermediate workspace is returned to zero.
    """
    if not isinstance(num_controls, int) or not 2 <= num_controls <= 10:
        raise ValueError("Control count must be between 2 and 10.")

    n = num_controls
    workspace_count = n - 1
    target = 2 * n - 1

    circuit = QuantumCircuit(2 * n)

    def apply(a, b, t, inverse=False):
        if relative_phase:
            gate = RCCXGate()
            circuit.append(gate.inverse() if inverse else gate, [a, b, t])
        else:
            circuit.ccx(a, b, t)

    apply(0, 1, n)

    for i in range(2, n):
        apply(n + i - 2, i, n + i - 1)

    circuit.cx(2 * n - 2, target)

    for i in reversed(range(2, n)):
        apply(n + i - 2, i, n + i - 1, True)

    apply(0, 1, n, True)

    circuit.name = (
        "relative_phase_compute_uncompute"
        if relative_phase else "standard_compute_uncompute"
    )

    circuit.metadata = {
        "smartselect_candidate_family": "reversible_and_chain",
        "relative_phase": relative_phase,
        "workspace_qubits": workspace_count,
        "control_qubits": n,
    }

    return circuit


def build_candidates(num_controls):
    return {
        "standard_compute_uncompute":
            build_and_chain(num_controls, False),
        "relative_phase_compute_uncompute":
            build_and_chain(num_controls, True),
    }


def validate_candidates(num_controls):
    """Compare coherent action on every control and target basis state.

    Controls and target are placed in superposition. Workspace starts clean.
    """
    candidates = build_candidates(num_controls)

    def prepare(circuit):
        test = QuantumCircuit(circuit.num_qubits)

        for q in range(num_controls):
            test.h(q)

        test.h(circuit.num_qubits - 1)
        test.compose(circuit, inplace=True)

        return Statevector.from_instruction(test)

    standard = prepare(candidates["standard_compute_uncompute"])
    relative = prepare(candidates["relative_phase_compute_uncompute"])

    difference = float(max(
        abs(a - b) for a, b in zip(standard.data, relative.data)
    ))

    workspace = list(range(
        num_controls,
        2 * num_controls - 1
    ))

    probabilities = relative.probabilities(qargs=workspace)
    workspace_zero = float(probabilities[0])

    passed = difference < 1e-9 and workspace_zero > 1 - 1e-9

    return {
        "controls": num_controls,
        "statevector_max_difference": difference,
        "workspace_zero_probability": workspace_zero,
        "passed": passed,
    }


def recommend_relative_phase_chain(
    num_controls,
    backend_name="FakeFez",
    *,
    return_compiled=False,
    hardware_profile=None,
):
    """Validate candidates before using SmartSelect's existing ranking."""
    validation = validate_candidates(num_controls)

    if not validation["passed"]:
        raise RuntimeError("Relative-phase candidate validation failed.")

    from .circuit_optimizer import select_candidates

    return select_candidates(
        build_candidates(num_controls),
        backend_name,
        return_compiled=return_compiled,
        hardware_profile=hardware_profile,
    )
