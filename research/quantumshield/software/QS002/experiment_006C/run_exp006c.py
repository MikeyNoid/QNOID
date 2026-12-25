import json
import sys
import hashlib
import numpy as np

from pathlib import Path
from qiskit import QuantumCircuit, qpy, transpile
from qiskit.quantum_info import Statevector

base = Path(sys.argv[1])
output = Path(sys.argv[2])
sys.path.insert(0, str(base))

from arithmetic.ripple_adder import (
    build_ripple_adder,
    build_inverse_ripple_adder
)

width = 4
adder = build_ripple_adder(width)
inverse = build_inverse_ripple_adder(width)

mask = (1 << width) - 1
addition_tests = 0
inverse_tests = 0

for a in range(16):
    for b in range(16):
        circuit = QuantumCircuit(adder.num_qubits)

        for bit in range(width):
            if (a >> bit) & 1:
                circuit.x(bit)
            if (b >> bit) & 1:
                circuit.x(width + bit)

        original_index = a + (b << width)

        circuit.compose(adder, inplace=True)
        state = Statevector.from_instruction(circuit)
        probabilities = np.abs(state.data)**2
        index = int(np.argmax(probabilities))

        assert np.isclose(probabilities[index], 1.0)

        observed_a = index & mask
        observed_b = (index >> width) & mask
        workspace = index >> (2 * width)

        assert observed_a == a
        assert observed_b == (a+b) % 16
        assert workspace == 0

        addition_tests += 1

        circuit.compose(inverse, inplace=True)
        recovered = Statevector.from_instruction(circuit)

        assert np.isclose(
            abs(recovered.data[original_index])**2, 1.0
        )

        inverse_tests += 1

compiled = transpile(
    adder,
    basis_gates=["u", "cx"],
    optimization_level=3
)

with (output / "QS006C_RIPPLE_ADDER_4BIT.qpy").open("wb") as f:
    qpy.dump(adder, f)

with (output / "QS006C_RIPPLE_ADDER_INVERSE_4BIT.qpy").open("wb") as f:
    qpy.dump(inverse, f)

report = {
    "experiment": "QS-002-EXP-006C",
    "status": "PASS",
    "implementation": "CDKMRippleCarryAdder",
    "register_width": width,
    "logical_qubits": adder.num_qubits,
    "addition_tests": addition_tests,
    "inverse_tests": inverse_tests,
    "workspace_restoration": True,
    "transpilation_basis": ["u", "cx"],
    "transpiled_gates": int(sum(compiled.count_ops().values())),
    "transpiled_depth": int(compiled.depth()),
    "gate_breakdown": {
        str(k): int(v) for k, v in compiled.count_ops().items()
    },
    "hardware_execution": False,
    "arbitrary_prime_modulus": False
}

report_path = output / "QS006C_RESULTS.json"
report_path.write_text(json.dumps(report, indent=2), encoding="utf-8")

digest = hashlib.sha256(report_path.read_bytes()).hexdigest()

(output / "QS006C_SHA256.txt").write_text(
    f"QS006C_RESULTS.json SHA256: {digest}\n",
    encoding="utf-8"
)

print("ADDITION TESTS:", addition_tests)
print("INVERSE TESTS:", inverse_tests)
print("WORKSPACE RESTORATION: PASS")
print("LOGICAL QUBITS:", adder.num_qubits)
print("TRANSPILED GATES:", report["transpiled_gates"])
print("TRANSPILED DEPTH:", report["transpiled_depth"])
print("QPY CIRCUITS: 2")
print("SHA256:", digest)
print("VALIDATION: PASS")
