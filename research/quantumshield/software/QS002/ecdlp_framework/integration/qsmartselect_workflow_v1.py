"""QS-HERON-053A: verified offline handover, not hardware submission."""
import hashlib
import io
import json

SCHEMA = "QNOID-QS-QSMARTSELECT-WORKFLOW-001"


def sha(payload):
    return hashlib.sha256(payload).hexdigest()


def canonical(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"),
                      allow_nan=False).encode("utf-8")


def require(condition, message):
    if not condition:
        raise ValueError(message)


def qpy_bytes(circuit):
    from qiskit import qpy
    stream = io.BytesIO()
    qpy.dump(circuit, stream)
    return stream.getvalue()


def load_circuit(payload):
    from qiskit import qpy
    circuits = qpy.load(io.BytesIO(payload))
    require(len(circuits) == 1, "Expected one QPY circuit")
    return circuits[0]


def create_workload(circuit):
    from .qsmartselect_bridge import workload_requirements
    require(not circuit.parameters, "Unbound circuit parameters")
    require(circuit.num_clbits == 0, "053A accepts unitary workloads only")
    payload = qpy_bytes(circuit)
    request = {"schema": SCHEMA, "producer": "QuantumShield",
               "consumer": "QSmartSelect", "workload": workload_requirements(circuit),
               "workload_sha256": sha(payload)}
    return request, payload


def verify_binding(request, original, response, optimised, expected_response_sha):
    require(request.get("schema") == SCHEMA, "Wrong request schema")
    require(request.get("producer") == "QuantumShield" and
            request.get("consumer") == "QSmartSelect", "Wrong request direction")
    require(request.get("workload_sha256") == sha(original), "Workload fingerprint mismatch")
    require(response.get("schema") == SCHEMA, "Wrong response schema")
    require(response.get("producer") == "QSmartSelect" and
            response.get("consumer") == "QuantumShield", "Wrong response direction")
    require(response.get("request_sha256") == sha(canonical(request)), "Wrong request binding")
    require(response.get("workload_sha256") == sha(original), "Wrong workload binding")
    require(response.get("compiled_sha256") == sha(optimised), "Compiled fingerprint mismatch")
    require(sha(canonical(response)) == expected_response_sha, "Response fingerprint mismatch")
    h, c = response["handover"], response["compilation"]
    require(h.get("schema") == "QSMARTSELECT-QS-HANDOVER-001", "Wrong handover schema")
    require(c.get("schema") == "QSMARTSELECT-COMPILATION-001", "Wrong compilation schema")
    require(h.get("producer") == "QSmartSelect" and h.get("consumer") == "QuantumShield",
            "Wrong hardware handover direction")
    require(h.get("quantumshield_workload") == request["workload"], "Workload requirements mismatch")
    require(h.get("backend") == c.get("backend"), "Backend mismatch")
    width = request["workload"]["required_qubits"]
    layout = h["recommended_physical_qubits"]
    require(type(width) is int and width >= 2, "Invalid logical width")
    require(h.get("required_qubits") == width == c.get("logical_qubits"), "Width mismatch")
    require(len(layout) == width and all(type(q) is int and q >= 0 for q in layout)
            and len(set(layout)) == width, "Invalid layout")
    require(layout == c.get("initial_layout"), "Ordered layout mismatch")
    for record in (h, c):
        require(record.get("use_fractional_gates") is True and
                record.get("optimization_level") == 3, "Heron policy mismatch")
        require(record.get("hardware_jobs_submitted") == 0, "Unexpected job submission")
    active = c["active_physical_qubits"]
    require(all(type(q) is int and q in layout for q in active) and
            c.get("within_recommended_region") is True and
            c.get("outside_recommended_region") == [], "Outside recommended region")
    require(response.get("execution_authorized") is False, "Execution not permitted in 053A")


def optimise(request, original, backend, top_k=10):
    """Call the existing QuantumShield bridge and QSmartSelect compiler once."""
    from .qsmartselect_bridge import request_hardware, workload_requirements
    from qsmartselect.integration.compilation_handover import compile_workload
    require(request.get("workload_sha256") == sha(original), "Workload fingerprint mismatch")
    circuit = load_circuit(original)
    require(workload_requirements(circuit) == request["workload"], "Wrong requirements")
    handover = request_hardware(circuit, backend, top_k=top_k)
    compiled, compilation = compile_workload(circuit, backend, handover)
    payload = qpy_bytes(compiled)
    response = {"schema": SCHEMA, "producer": "QSmartSelect", "consumer": "QuantumShield",
                "request_sha256": sha(canonical(request)), "workload_sha256": sha(original),
                "compiled_sha256": sha(payload), "handover": handover,
                "compilation": compilation, "execution_authorized": False}
    fingerprint = sha(canonical(response))
    verify_binding(request, original, response, payload, fingerprint)
    return response, payload, fingerprint


def validate_offline(request, original, response, optimised, expected_response_sha, backend):
    """QuantumShield acceptance for small unitary fixtures only. Never submits."""
    from qiskit.quantum_info import Operator
    from .qsmartselect_bridge import workload_requirements
    verify_binding(request, original, response, optimised, expected_response_sha)
    source, compiled = load_circuit(original), load_circuit(optimised)
    require(workload_requirements(source) == request["workload"], "Wrong source requirements")
    h, c = response["handover"], response["compilation"]
    require(str(backend.name) == h["backend"], "Wrong target backend")
    require({"cz", "rzz", "rx"}.issubset(backend.target.operation_names), "Missing native gates")
    require(compiled.num_qubits == backend.num_qubits, "Compiled target width mismatch")
    require(compiled.num_qubits <= 8, "Full operator validation limited to eight physical qubits")
    require(source.num_clbits == compiled.num_clbits == 0, "Non-unitary workload")
    layout = h["recommended_physical_qubits"]
    require(all(q < backend.num_qubits for q in layout), "Physical qubit outside backend range")
    require(compiled.layout is not None, "Missing transpiler layout")
    require(compiled.layout.initial_index_layout(filter_ancillas=True) == layout, "Actual layout mismatch")
    actual = set()
    for item in compiled.data:
        name = item.operation.name
        if name == "barrier":
            continue
        qargs = tuple(compiled.find_bit(q).index for q in item.qubits)
        actual.update(qargs)
        require(backend.target.instruction_supported(operation_name=name, qargs=qargs),
                "Unsupported compiled instruction")
    require(sorted(actual) == c["active_physical_qubits"], "Actual active qubits mismatch")
    require(actual <= set(layout), "Actual active qubits outside region")
    # The fixture uses equal source/target widths. A larger target needs
    # a separate ancilla-aware equivalence strategy; fail closed here.
    require(source.num_qubits == compiled.num_qubits, "053A requires equal-width fixture")
    require(Operator.from_circuit(compiled).equiv(Operator(source), atol=1e-9, rtol=1e-9),
            "Mathematical equivalence failed")
    return {"status": "PASS_OFFLINE_ONLY", "execution_authorized": False,
            "hardware_jobs_submitted": 0, "response_sha256": expected_response_sha}
