"""SmartSelect v0.4.0 synthetic experiment planning prototype."""

import copy
import hashlib
import io
import json
import math
import platform

from datetime import datetime, timezone
from importlib.metadata import version

import qiskit
from qiskit import qpy

import smartselect_v040_core as ss

VERSION = "0.4.0"
DEVELOPMENT_STATUS = "synthetic_prototype_pending_validation"

GROUPS = (
    "default", "best", "worst", "native",
    "random_01", "random_02", "random_03",
    "random_04", "random_05",
)

SETTINGS = tuple(ss.SETTINGS)

expected_identities = {
    (g, s) for g in GROUPS for s in SETTINGS
}

pins = {'smartselect_v040_core.py': 'cf1aadc5c15de369924a6521411b7b024a4c262d02f604ccdedcf9868097d62b', 'tests/test_compiled_submission_original.py': 'bb5feb1338c129a3461c0c9eef42abf931067de09bdb54ed553e80bf1b0bbffb', 'tests/test_dual_fingerprint_original.py': 'd60adbdf20983957ff8d8e8c4a0d655fa6ed7e427a07e454171e6539fc2f364a'}

def require(condition, message):
    if not condition:
        raise RuntimeError(message)

def digest(data):
    return hashlib.sha256(data).hexdigest()

def canonical_json(value):
    return json.dumps(value, sort_keys=True, separators=(',', ':'), allow_nan=False).encode('utf-8')

def serialize(circuit):
    buffer = io.BytesIO()
    qpy.dump([circuit], buffer, version=18)
    return buffer.getvalue()

def restore(payload):
    restored = qpy.load(io.BytesIO(payload))
    require(len(restored) == 1, 'Restored circuit inventory mismatch')
    return restored[0]

def finite_number(value):
    number = float(value)
    require(math.isfinite(number), 'Nonfinite circuit parameter')
    return number.hex()

def register_manifest(circuit, registers):
    return [{'name': register.name, 'size': register.size, 'indices': [circuit.find_bit(bit).index for bit in register]} for register in registers]

def original_manifest(circuit):
    require(circuit.layout is not None, 'Missing physical layout')
    require(not circuit.parameters, 'Unbound circuit parameters')
    allowed = {'id', 'rz', 'sx', 'x', 'cz', 'barrier', 'measure'}
    instructions = []
    for item in circuit.data:
        operation = item.operation
        require(operation.name in allowed, f'Unsupported operation: {operation.name}')
        require(getattr(operation, 'condition', None) is None, 'Conditional operation unsupported')
        instructions.append({'operation': operation.name, 'qubits': [circuit.find_bit(bit).index for bit in item.qubits], 'clbits': [circuit.find_bit(bit).index for bit in item.clbits], 'parameters': [finite_number(p) for p in operation.params]})
    return {'schema': 'qnoid-circuit-semantics-v1', 'num_qubits': circuit.num_qubits, 'num_clbits': circuit.num_clbits, 'global_phase': finite_number(circuit.global_phase), 'metadata': circuit.metadata, 'quantum_registers': register_manifest(circuit, circuit.qregs), 'classical_registers': register_manifest(circuit, circuit.cregs), 'initial_mapping': list(ss.initial_mapping(circuit)), 'final_mapping': list(ss.final_mapping(circuit)), 'full_initial_layout': list(circuit.layout.initial_index_layout(filter_ancillas=False)), 'full_final_layout': list(circuit.layout.final_index_layout(filter_ancillas=False)), 'measurement_mapping': ss.measurement_mapping(circuit), 'instructions': instructions}

def semantic_manifest(circuit):
    require(circuit.layout is not None, 'Missing physical layout')
    require(not circuit.parameters, 'Unbound circuit parameters')
    for item in circuit.data:
        validate_operation(item.operation, item.qubits, item.clbits)
    return original_manifest(circuit)

def semantic_fingerprint(circuit):
    return digest(canonical_json(semantic_manifest(circuit)))

def verify_binary(payload, expected_hash):
    require(digest(payload) == expected_hash, 'Binary fingerprint mismatch')

def verify_semantics(circuit, expected_hash):
    require(semantic_fingerprint(circuit) == expected_hash, 'Semantic fingerprint mismatch')

def build_plan(ordered):
    require(len(ordered) == 45, 'Invalid circuit inventory')
    records = []
    artifacts = {}
    for index, (record, circuit) in enumerate(ordered):
        require(record['submission_index'] == index, 'Submission index mismatch')
        payload = serialize(circuit)
        semantic_hash = semantic_fingerprint(circuit)
        filename = f'circuit_{index:03d}.qpy'
        evidence = copy.deepcopy(record)
        evidence['artifact'] = {'filename': filename, 'bytes': len(payload), 'binary_sha256': digest(payload), 'semantic_sha256': semantic_hash}
        artifacts[filename] = payload
        records.append(evidence)
    plan = {'schema': 'qnoid-experiment-plan-v1', 'experiment': '012', 'software_version': '0.4.0', 'execution_mode': 'synthetic_prototype', 'hardware_authorized': False, 'created_utc': datetime.now(timezone.utc).isoformat(), 'backend': 'synthetic_generic_backend_v2', 'selection_seed': 5012, 'submission_seed': 15012, 'transpiler_seed': 7, 'shots_per_circuit': 1000, 'circuit_count': 45, 'total_planned_shots': 45000, 'qpy_version': 18, 'python_version': platform.python_version(), 'packages': {name: version(name) for name in ('qiskit', 'qiskit-ibm-runtime', 'numpy', 'scipy')}, 'source_sha256': dict(pins), 'groups': list(GROUPS), 'settings': list(SETTINGS), 'statistics': {'method': 'Clopper-Pearson', 'family_size': 45, 'family_alpha': 0.05, 'local_alpha': 0.05 / 45, 'multiple_comparison_method': 'Bonferroni', 'entanglement_threshold': 0.5, 'fidelity_weights': {'ZZZ': 0.5, 'XXX': 0.25, 'XYY': 0.25, 'YXY': 0.25, 'YYX': 0.25}, 'fidelity_offset': -0.5}, 'calibration_sha256': records[0]['calibration_sha256'], 'submission_order': records, 'submission_evidence_sha256': digest(canonical_json([r for r, c in ordered])), 'limitations': ['Synthetic prototype; no hardware measurements.', 'Ranking is a calibration-based heuristic.', 'Named comparison groups may overlap.', 'Random controls are conditional on sampled chains.', 'Native layout discovery followed by fixed compilation.', 'Confidence intervals assume binomial shot marginals.', 'Trusted local measurement observables are assumed.', 'Submission order does not guarantee execution order.', 'Fingerprints do not authenticate quantum provenance.']}
    return (plan, artifacts)

def validate_plan(plan, artifacts, expected_hash):
    require(digest(canonical_json(plan)) == expected_hash, 'Plan fingerprint mismatch')
    require(plan['execution_mode'] == 'synthetic_prototype' and plan['hardware_authorized'] is False, 'Invalid execution authorization')
    require(type(plan['shots_per_circuit']) is int and plan['shots_per_circuit'] == 1000 and (plan['circuit_count'] == 45) and (plan['total_planned_shots'] == 45000), 'Invalid shot configuration')
    records = plan['submission_order']
    require(len(records) == 45, 'Invalid circuit inventory')
    require({(r['group'], r['setting']) for r in records} == expected_identities, 'Invalid circuit identities')
    expected_files = {f'circuit_{i:03d}.qpy' for i in range(45)}
    require(set(artifacts) == expected_files, 'Artifact inventory mismatch')
    original_records = []
    restored_circuits = []
    for index, record in enumerate(records):
        require(record['submission_index'] == index, 'Submission index mismatch')
        require(record['calibration_sha256'] == plan['calibration_sha256'], 'Calibration binding mismatch')
        evidence = copy.deepcopy(record)
        artifact = evidence.pop('artifact')
        original_records.append(evidence)
        require(artifact['filename'] == f'circuit_{index:03d}.qpy', 'Artifact filename mismatch')
        payload = artifacts[artifact['filename']]
        require(len(payload) == artifact['bytes'], 'Artifact size mismatch')
        verify_binary(payload, artifact['binary_sha256'])
        circuit = restore(payload)
        verify_semantics(circuit, artifact['semantic_sha256'])
        require(list(ss.initial_mapping(circuit)) == record['selected'] and list(ss.final_mapping(circuit)) == record['selected'], 'Restored layout mismatch')
        restored_circuits.append(circuit)
    require(digest(canonical_json(original_records)) == plan['submission_evidence_sha256'], 'Submission evidence fingerprint mismatch')
    return restored_circuits

from datetime import timedelta

trusted_metadata = {'schema': 'qnoid-experiment-plan-v1', 'experiment': '012', 'software_version': '0.4.0', 'execution_mode': 'synthetic_prototype', 'hardware_authorized': False, 'backend': 'synthetic_generic_backend_v2', 'selection_seed': 5012, 'submission_seed': 15012, 'transpiler_seed': 7, 'shots_per_circuit': 1000, 'circuit_count': 45, 'total_planned_shots': 45000, 'qpy_version': 18, 'python_version': platform.python_version(), 'packages': {name: version(name) for name in ('qiskit', 'qiskit-ibm-runtime', 'numpy', 'scipy')}, 'source_sha256': {'smartselect_v040_core.py': 'cf1aadc5c15de369924a6521411b7b024a4c262d02f604ccdedcf9868097d62b', 'tests/test_compiled_submission_original.py': 'bb5feb1338c129a3461c0c9eef42abf931067de09bdb54ed553e80bf1b0bbffb', 'tests/test_dual_fingerprint_original.py': 'd60adbdf20983957ff8d8e8c4a0d655fa6ed7e427a07e454171e6539fc2f364a'}, 'groups': ['default', 'best', 'worst', 'native', 'random_01', 'random_02', 'random_03', 'random_04', 'random_05'], 'settings': ['ZZZ', 'XXX', 'XYY', 'YXY', 'YYX'], 'statistics': {'method': 'Clopper-Pearson', 'family_size': 45, 'family_alpha': 0.05, 'local_alpha': 0.05 / 45, 'multiple_comparison_method': 'Bonferroni', 'entanglement_threshold': 0.5, 'fidelity_weights': {'ZZZ': 0.5, 'XXX': 0.25, 'XYY': 0.25, 'YXY': 0.25, 'YYX': 0.25}, 'fidelity_offset': -0.5}, 'limitations': ['Synthetic prototype; no hardware measurements.', 'Ranking is a calibration-based heuristic.', 'Named comparison groups may overlap.', 'Random controls are conditional on sampled chains.', 'Native layout discovery followed by fixed compilation.', 'Confidence intervals assume binomial shot marginals.', 'Trusted local measurement observables are assumed.', 'Submission order does not guarantee execution order.', 'Fingerprints do not authenticate quantum provenance.']}

expected_fields = set(trusted_metadata) | {'created_utc', 'calibration_sha256', 'submission_order', 'submission_evidence_sha256'}

def validate_metadata(candidate_plan):
    require(type(candidate_plan) is dict, 'Plan must be a dictionary')
    require(set(candidate_plan) == expected_fields, 'Unexpected plan schema fields')
    for field, expected in trusted_metadata.items():
        actual = candidate_plan[field]
        require(canonical_json(actual) == canonical_json(expected), f'Trusted metadata mismatch: {field}')
    timestamp = candidate_plan['created_utc']
    require(type(timestamp) is str, 'Invalid timestamp type')
    try:
        parsed = datetime.fromisoformat(timestamp)
    except ValueError as exc:
        raise RuntimeError('Invalid creation timestamp') from exc
    require(parsed.utcoffset() == timedelta(0), 'Creation timestamp must use UTC')
    require(parsed <= datetime.now(timezone.utc) + timedelta(minutes=5), 'Creation timestamp is in the future')
    for field in ('calibration_sha256', 'submission_evidence_sha256'):
        value = candidate_plan[field]
        require(type(value) is str and len(value) == 64 and all((c in '0123456789abcdef' for c in value)), f'Invalid fingerprint format: {field}')
    return True

def validate_strengthened(candidate_plan, candidate_artifacts, expected_hash):
    validate_metadata(candidate_plan)
    return validate_plan(candidate_plan, candidate_artifacts, expected_hash)

def _validate_bound_after_boundary(candidate_plan, candidate_artifacts, expected_hash, trusted_records, trusted_semantics, trusted_calibration_hash, trusted_submission_hash):
    restored_circuits = validate_strengthened(candidate_plan, candidate_artifacts, expected_hash)
    require(candidate_plan['calibration_sha256'] == trusted_calibration_hash, 'Independent calibration binding mismatch')
    require(candidate_plan['submission_evidence_sha256'] == trusted_submission_hash, 'Independent submission fingerprint mismatch')
    records = candidate_plan['submission_order']
    require(len(records) == len(trusted_records), 'Independent record inventory mismatch')
    for index, record in enumerate(records):
        actual = copy.deepcopy(record)
        artifact = actual.pop('artifact')
        require(canonical_json(actual) == canonical_json(trusted_records[index]), f'Independent record mismatch: {index}')
        require(artifact['semantic_sha256'] == trusted_semantics[index], f'Independent semantic binding mismatch: {index}')
        require(semantic_fingerprint(restored_circuits[index]) == trusted_semantics[index], f'Independent restored circuit mismatch: {index}')
    return restored_circuits

def validate_bound(candidate_plan, candidate_artifacts, expected_hash, trusted_records, trusted_semantics, trusted_calibration_hash, trusted_submission_hash, trusted_binary_inventory):
    validate_metadata(candidate_plan)
    validate_artifact_boundary(candidate_plan, candidate_artifacts, expected_hash, trusted_records, trusted_semantics, trusted_calibration_hash, trusted_submission_hash, trusted_binary_inventory)
    return _validate_bound_after_boundary(candidate_plan, candidate_artifacts, expected_hash, trusted_records, trusted_semantics, trusted_calibration_hash, trusted_submission_hash)


from qiskit.circuit import Barrier, Measure
from qiskit.circuit.library import (
    IGate, RZGate, SXGate, XGate, CZGate
)

specifications = {'id': (IGate, IGate(), 1, 0, 0), 'rz': (RZGate, RZGate(0.0), 1, 0, 1), 'sx': (SXGate, SXGate(), 1, 0, 0), 'x': (XGate, XGate(), 1, 0, 0), 'cz': (CZGate, CZGate(), 2, 0, 0), 'barrier': (Barrier, Barrier(3), 3, 0, 0), 'measure': (Measure, Measure(), 1, 1, 0)}

def validate_operation(operation, qargs, cargs):
    name = operation.name
    require(name in specifications, f'Unsupported operation: {name}')
    cls, reference, nq, nc, np = specifications[name]
    require(type(operation) in {cls, type(reference)}, f'Unexpected concrete operation class: {name}')
    require(operation.base_class is cls, f'Unexpected operation base class: {name}')
    require(operation.num_qubits == nq and operation.num_clbits == nc, f'Invalid declared operation dimensions: {name}')
    require(len(qargs) == nq and len(cargs) == nc, f'Invalid instruction dimensions: {name}')
    require(len(set(qargs)) == nq and len(set(cargs)) == nc, f'Duplicate instruction operands: {name}')
    require(getattr(operation, 'condition', None) is None, f'Conditional operation unsupported: {name}')
    require(getattr(operation, 'label', None) is None, f'Labelled operation unsupported: {name}')
    require(len(operation.params) == np, f'Invalid operation parameter count: {name}')
    for value in operation.params:
        require(type(value) is float, f'Invalid operation parameter type: {name}')
        require(math.isfinite(value), f'Nonfinite operation parameter: {name}')
    return True

def valid_hash(value):
    return type(value) is str and len(value) == 64 and all((c in '0123456789abcdef' for c in value))

def validate_artifact_boundary(candidate_plan, candidate_artifacts, expected_plan_hash, trusted_records, trusted_semantics, trusted_calibration_hash, trusted_submission_hash, trusted_binary_inventory):
    require(type(candidate_plan) is dict, 'Invalid plan type')
    require(valid_hash(expected_plan_hash), 'Invalid expected plan fingerprint')
    require(digest(canonical_json(candidate_plan)) == expected_plan_hash, 'Plan fingerprint mismatch')
    require(candidate_plan.get('execution_mode') == 'synthetic_prototype' and candidate_plan.get('hardware_authorized') is False, 'Invalid execution authorization')
    require(candidate_plan.get('calibration_sha256') == trusted_calibration_hash, 'Independent calibration binding mismatch')
    require(candidate_plan.get('submission_evidence_sha256') == trusted_submission_hash, 'Independent submission fingerprint mismatch')
    records = candidate_plan.get('submission_order')
    require(type(records) is list and len(records) == 45, 'Invalid submission inventory')
    require(len(trusted_records) == 45 and len(trusted_semantics) == 45, 'Invalid trusted reference inventory')
    expected_files = {f'circuit_{i:03d}.qpy' for i in range(45)}
    require(type(candidate_artifacts) is dict and set(candidate_artifacts) == expected_files, 'Artifact inventory mismatch')
    require(type(trusted_binary_inventory) is dict and set(trusted_binary_inventory) == expected_files, 'Trusted binary inventory mismatch')
    for index, record in enumerate(records):
        require(type(record) is dict, f'Invalid record type: {index}')
        require(set(record) == set(trusted_records[index]) | {'artifact'}, f'Invalid record schema: {index}')
        actual = copy.deepcopy(record)
        artifact = actual.pop('artifact')
        require(canonical_json(actual) == canonical_json(trusted_records[index]), f'Independent record mismatch: {index}')
        require(type(artifact) is dict, f'Invalid artifact metadata type: {index}')
        require(set(artifact) == {'filename', 'bytes', 'binary_sha256', 'semantic_sha256'}, f'Invalid artifact schema: {index}')
        filename = f'circuit_{index:03d}.qpy'
        require(type(artifact['filename']) is str and artifact['filename'] == filename, f'Invalid artifact filename: {index}')
        require(type(artifact['bytes']) is int and artifact['bytes'] > 0, f'Invalid artifact size type: {index}')
        require(valid_hash(artifact['binary_sha256']), f'Invalid binary fingerprint format: {index}')
        require(valid_hash(artifact['semantic_sha256']), f'Invalid semantic fingerprint format: {index}')
        require(artifact['semantic_sha256'] == trusted_semantics[index], f'Independent semantic binding mismatch: {index}')
        payload = candidate_artifacts[filename]
        require(type(payload) is bytes, f'Invalid artifact payload type: {index}')
        require(len(payload) == artifact['bytes'], f'Artifact size mismatch: {index}')
        require(digest(payload) == artifact['binary_sha256'], f'Artifact binary fingerprint mismatch: {index}')
        trusted = trusted_binary_inventory[filename]
        require(type(trusted) is dict and set(trusted) == {'bytes', 'binary_sha256'}, f'Invalid trusted binary schema: {index}')
        require(canonical_json(trusted) == canonical_json({'bytes': artifact['bytes'], 'binary_sha256': artifact['binary_sha256']}), f'Independent binary binding mismatch: {index}')
    return True
