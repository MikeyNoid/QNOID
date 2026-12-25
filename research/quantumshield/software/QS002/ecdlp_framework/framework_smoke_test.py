
import sys
from pathlib import Path

base = Path(sys.argv[1]).resolve()
sys.path.insert(0, str(base))

from core.curve_parameters import CurveConfig
from core.elliptic_curve import validate_curve, point_multiply
from oracles.lookup_oracle import build_lookup_oracle
from quantum.ecdlp_circuit import build_ecdlp_circuit
from quantum.resource_estimator import estimate_lookup_feasibility

c11 = CurveConfig.load(base/"configs/curve_order11.json")
c53 = CurveConfig.load(base/"configs/curve_order53.json")
secp = CurveConfig.load(base/"configs/secp256k1.json")

for c in (c11, c53, secp):
    validate_curve(c)

q11 = point_multiply(c11.reference_private_key, c11.generator, c11)
q53 = point_multiply(c53.reference_private_key, c53.generator, c53)

if q11 != (14, 15):
    raise RuntimeError("Order-11 public key mismatch.")

if q53 != (86, 56):
    raise RuntimeError("Order-53 public key mismatch.")

oracle, info = build_lookup_oracle(c11)
circuit, circuit_info = build_ecdlp_circuit(c11)

if circuit.num_qubits != 12:
    raise RuntimeError("Unexpected order-11 circuit size.")

if estimate_lookup_feasibility(c53)["lookup_supported"]:
    raise RuntimeError("Order-53 lookup restriction failed.")

if estimate_lookup_feasibility(secp)["lookup_supported"]:
    raise RuntimeError("secp256k1 lookup restriction failed.")

print("QS002 REUSABLE ECDLP FRAMEWORK")
print("CURVES VALIDATED: 3/3")
print("ORDER-11 PUBLIC KEY:", q11)
print("ORDER-53 PUBLIC KEY:", q53)
print("SECP256K1 PARAMETERS: PASS")
print("ORDER-11 ORACLE QUBITS:", info["total_qubits"])
print("ORDER-11 CIRCUIT QUBITS:", circuit.num_qubits)
print("ORDER-11 GATES:", circuit_info["gate_count"])
print("ORDER-11 DEPTH:", circuit_info["depth"])
print("ORDER-53 LOOKUP RESTRICTION: PASS")
print("SECP256K1 LOOKUP RESTRICTION: PASS")
print("HARDWARE EXECUTION: FALSE")
print("OVERALL: PASS")
