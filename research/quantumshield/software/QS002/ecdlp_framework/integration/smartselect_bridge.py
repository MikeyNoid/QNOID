import sys
from pathlib import Path
from qiskit import QuantumCircuit

QS_ROOT = Path(__file__).resolve().parents[1]
SMART_ROOT = QS_ROOT.parents[3] / "smartselect_circuit_optimizer"

if not SMART_ROOT.is_dir():
    raise RuntimeError(f"SmartSelect source not found: {SMART_ROOT}")

sys.path.insert(0, str(QS_ROOT.parent))
sys.path.insert(0, str(SMART_ROOT))
sys.path.insert(0, str(SMART_ROOT / "integration"))

from quantumshield_selector import (
    recommend_mcx_variants,
    select_candidates,
)

from ecdlp_framework.arithmetic.modular_prime import (
    build_prime_modular_sum_oracle,
)
from ecdlp_framework.arithmetic.modular_power2 import (
    build_modular_adder,
)
from ecdlp_framework.arithmetic.ripple_adder import (
    build_ripple_adder,
)
from ecdlp_framework.quantum.ecdlp_circuit import (
    build_ecdlp_circuit,
)


def _as_circuit(obj):
    if isinstance(obj, QuantumCircuit):
        return obj

    circuit = QuantumCircuit(obj.num_qubits)
    circuit.append(obj, circuit.qubits)
    return circuit


def recommend_prime_modular_sum(
    p, backend_name="FakeFez", *, return_compiled=False,
    duration_aware=False
):
    circuit, metadata = build_prime_modular_sum_oracle(p)
    selected, recommendation = recommend_mcx_variants(
        circuit,
        backend_name,
        return_compiled=return_compiled,
        duration_aware=duration_aware,
    )
    metadata = dict(metadata)
    metadata["smartselect_recommendation"] = recommendation
    return selected, metadata


def recommend_ecdlp_lookup(
    curve, backend_name="FakeFez", max_lookup_bits=4,
    *, return_compiled=False, duration_aware=False
):
    circuit, metadata = build_ecdlp_circuit(
        curve, max_lookup_bits
    )
    selected, recommendation = recommend_mcx_variants(
        circuit,
        backend_name,
        return_compiled=return_compiled,
        duration_aware=duration_aware,
    )
    metadata = dict(metadata)
    metadata["smartselect_recommendation"] = recommendation
    return selected, metadata


def recommend_power2_adder(
    width, backend_name="FakeFez", *, return_compiled=False,
    duration_aware=False
):
    candidates = {
        "CDKM_RIPPLE": build_ripple_adder(width),
        "MODULAR_ADDER": _as_circuit(build_modular_adder(width)),
    }
    selected, recommendation = select_candidates(
        candidates,
        backend_name,
        return_compiled=return_compiled,
        duration_aware=duration_aware,
    )
    return selected, {
        "width": width,
        "operation": "addition modulo 2**width",
        "smartselect_recommendation": recommendation,
    }


def recommend_prime_modular_sum_execution(
    p, a, b, backend_name="FakeFez", *, y=0
):
    oracle, metadata = build_prime_modular_sum_oracle(p)
    width = metadata["register_width"]

    if not (0 <= a < p and 0 <= b < p):
        raise ValueError("Input values outside valid range.")

    if not 0 <= y < (1 << width):
        raise ValueError("Output input state outside register range.")

    circuit = QuantumCircuit(
        oracle.num_qubits,
        oracle.num_qubits,
        name=f"QS_MOD_SUM_{p}_{a}_{b}_{y}"
    )

    for offset, value in (
        (0, a),
        (width, b),
        (2 * width, y),
    ):
        for bit in range(width):
            if (value >> bit) & 1:
                circuit.x(offset + bit)

    circuit.compose(oracle, inplace=True)

    circuit.measure(
        list(range(oracle.num_qubits)),
        list(range(oracle.num_qubits))
    )

    expected_y = y ^ ((a + b) % p)

    expected_bitstring = (
        format(expected_y, f"0{width}b")
        + format(b, f"0{width}b")
        + format(a, f"0{width}b")
    )

    selected, recommendation = recommend_mcx_variants(
        circuit,
        backend_name,
        return_compiled=True
    )

    metadata = dict(metadata)
    metadata.update({
        "input_a": a,
        "input_b": b,
        "input_y": y,
        "expected_y": expected_y,
        "expected_bitstring": expected_bitstring,
        "measured_logical_qubits": oracle.num_qubits,
        "smartselect_recommendation": recommendation,
    })

    return selected, metadata
