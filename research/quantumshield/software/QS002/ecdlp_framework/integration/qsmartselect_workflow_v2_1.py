"""QuantumShield -> QSmartSelect multi-seed routing and exact native synthesis -> QuantumShield.

Compile-only contract; this is NOT an execution plan. The mathematical owner
provides the native semantic validator for each workload. Old v1 remains fixed.
"""
from research.qsmartselect.integration.workload_selection_v2 import canonical, require, sha
from research.qsmartselect.integration.workload_selection_v2_1 import POLICY, select_workload

SCHEMA = "QNOID-QS-QSMARTSELECT-WORKFLOW-002-1"

def optimise(request, original, backend, validate_native, *, max_compact_qubits=13):
    """Consume the existing QuantumShield v1 workload contract without mutation."""
    from .qsmartselect_workflow_v1 import SCHEMA as REQUEST_SCHEMA, load_circuit
    from .qsmartselect_bridge import workload_requirements
    require(request.get("schema") == REQUEST_SCHEMA and request.get("producer") == "QuantumShield"
            and request.get("consumer") == "QSmartSelect", "Wrong workload request")
    require(request.get("workload_sha256") == sha(original), "Workload fingerprint mismatch")
    require(workload_requirements(load_circuit(original)) == request["workload"], "Requirements mismatch")
    report, payloads = select_workload(original, backend, validate_native,
                                      max_compact_qubits=max_compact_qubits)
    winner = report["recommended"]
    if winner is None:
        return report, payloads, None
    native = payloads[winner["name"]]
    require(sha(native) == winner["sha256"], "Compiled fingerprint mismatch")
    record = winner["record"]
    response = {"schema": SCHEMA, "policy": POLICY, "producer": "QSmartSelect",
                "consumer": "QuantumShield", "request_sha256": sha(canonical(request)),
                "workload_sha256": sha(original), "compiled_sha256": sha(native),
                "backend": report["backend"], "calibration_sha256": report["calibration_sha256"],
                "report_sha256": sha(canonical(report)),
                "candidate": winner["name"], "seed": winner["seed"],
                "initial_layout": record["initial_layout"], "final_layout": record["final_layout"],
                "active_physical_qubits": record["active_physical_qubits"],
                "validation_status": "PASS_FULL_VALID_SUBSPACE",
                "execution_authorized": False}
    return report, payloads, response
