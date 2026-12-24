"""QNOID SmartSelect v0.4.0 synthetic storage prototype."""

import copy
import hashlib
import json
import os
import re
from pathlib import Path

MAX_FILE_BYTES = 16 * 1024 * 1024

CONTROL_FILES = {'plan.json', 'plan.sha256', 'trusted_manifest.json', 'trusted_manifest.sha256', 'COMPLETE.json'}

MAX_BUNDLE_BYTES = 64 * 1024 * 1024

CIRCUIT_COUNT = 45

PLANNING_SOURCE_HASH = 'd0afad8bd8432bd64fc5dd41f4f4b53d7cded91653997f381d7ea677cc66b7db'

MANIFEST_FIELDS = {'schema', 'experiment', 'software_version', 'execution_mode', 'hardware_authorized', 'planning_source_sha256', 'plan', 'calibration_sha256', 'submission_evidence_sha256', 'semantic_inventory_sha256', 'circuit_count', 'total_artifact_bytes', 'artifacts'}

ARTIFACT_FIELDS = {'submission_index', 'filename', 'bytes', 'binary_sha256', 'semantic_sha256', 'submission_record_sha256'}

def require(condition, message):
    if not condition:
        raise RuntimeError(message)

def digest(data):
    return hashlib.sha256(data).hexdigest()

def canonical_json(value):
    return json.dumps(value, sort_keys=True, separators=(',', ':'), ensure_ascii=True, allow_nan=False).encode('utf-8')

def valid_hash(value):
    return type(value) is str and re.fullmatch('[0-9a-f]{64}', value) is not None

def valid_filename(name):
    if type(name) is not str:
        return False
    if name in CONTROL_FILES:
        return True
    match = re.fullmatch('circuit_([0-9]{3})\\.qpy', name)
    return match is not None and 0 <= int(match.group(1)) < 45

def checked_directory(directory):
    directory = Path(directory)
    require(directory.is_absolute(), 'Directory must be absolute')
    for path in (directory, *directory.parents):
        require(not path.is_symlink() and (not path.is_junction()), 'Linked directory unsupported')
    require(directory.is_dir(), 'Directory does not exist')
    return directory

def checked_path(directory, filename):
    require(valid_filename(filename), 'Invalid storage filename')
    directory = checked_directory(directory)
    path = directory / filename
    require(not path.is_symlink() and (not path.is_junction()), 'Linked storage path unsupported')
    return path

def write_exclusive(directory, filename, payload):
    require(type(payload) is bytes, 'Invalid storage payload type')
    require(0 < len(payload) <= MAX_FILE_BYTES, 'Invalid storage payload size')
    path = checked_path(directory, filename)
    try:
        with path.open('xb') as stream:
            written = stream.write(payload)
            require(written == len(payload), 'Incomplete file write')
            stream.flush()
            os.fsync(stream.fileno())
    except FileExistsError as exc:
        raise RuntimeError('Storage destination already exists') from exc
    return {'filename': filename, 'bytes': len(payload), 'sha256': digest(payload)}

def read_verified(directory, filename, expected_size, expected_hash):
    require(type(expected_size) is int and 0 < expected_size <= MAX_FILE_BYTES, 'Invalid expected file size')
    require(valid_hash(expected_hash), 'Invalid expected fingerprint')
    path = checked_path(directory, filename)
    require(path.is_file(), 'Storage file missing')
    with path.open('rb') as stream:
        require(os.fstat(stream.fileno()).st_size == expected_size, 'Stored file size mismatch')
        payload = stream.read(expected_size + 1)
    require(len(payload) == expected_size, 'Stored file size mismatch')
    require(digest(payload) == expected_hash, 'Stored file fingerprint mismatch')
    return payload

def require_completion(directory, expected_manifest_hash):
    require(valid_hash(expected_manifest_hash), 'Invalid trusted manifest fingerprint')
    path = checked_path(directory, 'COMPLETE.json')
    require(path.is_file(), 'Completion marker missing')
    expected = canonical_json({'schema': 'qnoid-storage-completion-v1', 'execution_mode': 'synthetic_prototype', 'manifest_sha256': expected_manifest_hash})
    return read_verified(directory, 'COMPLETE.json', len(expected), digest(expected))

def valid_size(value):
    return type(value) is int and 0 < value <= MAX_FILE_BYTES

def semantic_inventory(records):
    return [{'submission_index': record['submission_index'], 'submission_record_sha256': record['submission_record_sha256'], 'semantic_sha256': record['semantic_sha256']} for record in records]

def build_manifest(plan_bytes, artifact_records, calibration_hash, submission_hash):
    require(type(plan_bytes) is bytes and valid_size(len(plan_bytes)), 'Invalid plan payload')
    require(type(artifact_records) is list, 'Invalid artifact inventory type')
    records = copy.deepcopy(artifact_records)
    manifest = {'schema': 'qnoid-trusted-storage-manifest-v1', 'experiment': '012', 'software_version': '0.4.0', 'execution_mode': 'synthetic_prototype', 'hardware_authorized': False, 'planning_source_sha256': PLANNING_SOURCE_HASH, 'plan': {'filename': 'plan.json', 'bytes': len(plan_bytes), 'sha256': digest(plan_bytes)}, 'calibration_sha256': calibration_hash, 'submission_evidence_sha256': submission_hash, 'semantic_inventory_sha256': digest(canonical_json(semantic_inventory(records))), 'circuit_count': CIRCUIT_COUNT, 'total_artifact_bytes': sum((record['bytes'] for record in records)), 'artifacts': records}
    validate_manifest_schema(manifest)
    return manifest

def validate_manifest_schema(manifest):
    require(type(manifest) is dict, 'Invalid manifest type')
    require(set(manifest) == MANIFEST_FIELDS, 'Invalid manifest schema fields')
    fixed = {'schema': 'qnoid-trusted-storage-manifest-v1', 'experiment': '012', 'software_version': '0.4.0', 'execution_mode': 'synthetic_prototype', 'hardware_authorized': False, 'planning_source_sha256': PLANNING_SOURCE_HASH, 'circuit_count': CIRCUIT_COUNT}
    for field, expected in fixed.items():
        require(type(manifest[field]) is type(expected) and manifest[field] == expected, f'Invalid fixed manifest field: {field}')
    for field in ('calibration_sha256', 'submission_evidence_sha256', 'semantic_inventory_sha256'):
        require(valid_hash(manifest[field]), f'Invalid manifest fingerprint: {field}')
    plan = manifest['plan']
    require(type(plan) is dict and set(plan) == {'filename', 'bytes', 'sha256'}, 'Invalid plan reference schema')
    require(type(plan['filename']) is str and plan['filename'] == 'plan.json', 'Invalid plan filename')
    require(valid_size(plan['bytes']), 'Invalid plan size')
    require(valid_hash(plan['sha256']), 'Invalid plan fingerprint')
    records = manifest['artifacts']
    require(type(records) is list and len(records) == CIRCUIT_COUNT, 'Invalid artifact inventory')
    total = 0
    for index, record in enumerate(records):
        require(type(record) is dict and set(record) == ARTIFACT_FIELDS, f'Invalid artifact record schema: {index}')
        require(type(record['submission_index']) is int and record['submission_index'] == index, f'Invalid submission index: {index}')
        require(type(record['filename']) is str and record['filename'] == f'circuit_{index:03d}.qpy', f'Invalid artifact filename: {index}')
        require(valid_size(record['bytes']), f'Invalid artifact size: {index}')
        for field in ('binary_sha256', 'semantic_sha256', 'submission_record_sha256'):
            require(valid_hash(record[field]), f'Invalid artifact fingerprint: {index}: {field}')
        total += record['bytes']
    require(type(manifest['total_artifact_bytes']) is int and manifest['total_artifact_bytes'] == total, 'Invalid total artifact size')
    require(total + plan['bytes'] <= MAX_BUNDLE_BYTES, 'Bundle payload size limit exceeded')
    require(manifest['semantic_inventory_sha256'] == digest(canonical_json(semantic_inventory(records))), 'Semantic inventory fingerprint mismatch')
    return True

def validate_manifest(manifest, expected_manifest_hash):
    require(valid_hash(expected_manifest_hash), 'Invalid trusted manifest fingerprint')
    validate_manifest_schema(manifest)
    require(digest(canonical_json(manifest)) == expected_manifest_hash, 'Trusted manifest fingerprint mismatch')
    return True

require(valid_hash(PLANNING_SOURCE_HASH), 'Invalid planning source fingerprint format')
