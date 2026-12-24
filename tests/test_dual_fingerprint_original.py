import hashlib
import io
import json
import math
import runpy
from pathlib import Path

import qiskit
from qiskit import qpy

print("=== STEP 143A.3F.7B.2 - DUAL FINGERPRINTS ===")

def require(condition, message):
    if not condition:
        raise RuntimeError(message)

def digest(data):
    return hashlib.sha256(data).hexdigest()

def canonical_json(value):
    return json.dumps(
        value,
        sort_keys=True,
        separators=(",", ":"),
        allow_nan=False
    ).encode("utf-8")

root = Path.cwd().resolve()
source = root / "tests/test_compiled_submission_original.py"

expected = (
    "bb5feb1338c129a3461c0c9eef42abf931"
    "067de09bdb54ed553e80bf1b0bbffb"
)

require(
    digest(source.read_bytes()) == expected,
    "Integration source fingerprint mismatch"
)

sidecar = source.with_suffix(".sha256")

require(
    sidecar.read_bytes() ==
    f"{expected}  {source.name}\n".encode("ascii"),
    "Integration sidecar mismatch"
)

require(
    qiskit.__version__ == "2.6.3"
    and qpy.QPY_VERSION == 18,
    "Unexpected serialization environment"
)

state = runpy.run_path(
    str(source),
    run_name="__main__"
)

require(
    len(state["checks"]) == 200,
    "Inherited integration checks mismatch"
)

protected = dict(state["protected"])
protected[source] = expected
protected[sidecar] = digest(sidecar.read_bytes())

require(
    len(protected) == 207,
    "Protected inventory mismatch"
)

ss = state["ss"]
circuits = state["submission_circuits"]
records = state["submission_records"]

require(
    len(circuits) == len(records) == 45,
    "Submission inventory mismatch"
)

def serialize(circuit):
    buffer = io.BytesIO()
    qpy.dump([circuit], buffer, version=18)
    return buffer.getvalue()

def restore(payload):
    restored = qpy.load(io.BytesIO(payload))

    require(
        len(restored) == 1,
        "Restored circuit inventory mismatch"
    )

    return restored[0]

def finite_number(value):
    number = float(value)

    require(
        math.isfinite(number),
        "Nonfinite circuit parameter"
    )

    return number.hex()

def register_manifest(circuit, registers):
    return [
        {
            "name": register.name,
            "size": register.size,
            "indices": [
                circuit.find_bit(bit).index
                for bit in register
            ]
        }
        for register in registers
    ]

def semantic_manifest(circuit):
    require(
        circuit.layout is not None,
        "Missing physical layout"
    )

    require(
        not circuit.parameters,
        "Unbound circuit parameters"
    )

    allowed = {
        "id", "rz", "sx", "x",
        "cz", "barrier", "measure"
    }

    instructions = []

    for item in circuit.data:
        operation = item.operation

        require(
            operation.name in allowed,
            f"Unsupported operation: {operation.name}"
        )

        require(
            getattr(operation, "condition", None) is None,
            "Conditional operation unsupported"
        )

        instructions.append({
            "operation": operation.name,
            "qubits": [
                circuit.find_bit(bit).index
                for bit in item.qubits
            ],
            "clbits": [
                circuit.find_bit(bit).index
                for bit in item.clbits
            ],
            "parameters": [
                finite_number(p)
                for p in operation.params
            ]
        })

    return {
        "schema": "qnoid-circuit-semantics-v1",
        "num_qubits": circuit.num_qubits,
        "num_clbits": circuit.num_clbits,
        "global_phase": finite_number(
            circuit.global_phase
        ),
        "metadata": circuit.metadata,
        "quantum_registers": register_manifest(
            circuit, circuit.qregs
        ),
        "classical_registers": register_manifest(
            circuit, circuit.cregs
        ),
        "initial_mapping": list(
            ss.initial_mapping(circuit)
        ),
        "final_mapping": list(
            ss.final_mapping(circuit)
        ),
        "full_initial_layout": list(
            circuit.layout.initial_index_layout(
                filter_ancillas=False
            )
        ),
        "full_final_layout": list(
            circuit.layout.final_index_layout(
                filter_ancillas=False
            )
        ),
        "measurement_mapping": ss.measurement_mapping(
            circuit
        ),
        "instructions": instructions
    }

def semantic_fingerprint(circuit):
    return digest(
        canonical_json(semantic_manifest(circuit))
    )

def verify_binary(payload, expected_hash):
    require(
        digest(payload) == expected_hash,
        "Binary fingerprint mismatch"
    )

def verify_semantics(circuit, expected_hash):
    require(
        semantic_fingerprint(circuit) == expected_hash,
        "Semantic fingerprint mismatch"
    )

checks = []

def check(condition, message):
    require(condition, message)
    checks.append(message)
    print(f"DUAL PASS {len(checks):03d}: {message}")

def rejected(action, expected_error):
    try:
        action()
    except RuntimeError as error:
        check(
            str(error) == expected_error,
            f"Expected rejection: {expected_error}"
        )
    else:
        raise RuntimeError(
            f"Unexpected acceptance: {expected_error}"
        )

evidence = []
binary_variations = 0
original_hashes = []

try:
    print()
    print("=== ALL 45 CIRCUIT FINGERPRINTS ===")

    for index, (circuit, record) in enumerate(
        zip(circuits, records)
    ):
        identity = (
            f"{record['group']}/{record['setting']}"
        )

        original = semantic_fingerprint(circuit)
        original_hashes.append(original)

        check(
            record["submission_index"] == index,
            f"{identity}: submission index"
        )

        check(
            len(circuit.cregs) == 1
            and circuit.cregs[0].name == "c"
            and circuit.cregs[0].size == 3,
            f"{identity}: classical register"
        )

        payloads = [
            serialize(circuit)
            for _ in range(3)
        ]

        binary_hashes = [
            digest(payload)
            for payload in payloads
        ]

        if len(set(binary_hashes)) > 1:
            binary_variations += 1

        for sample, payload in enumerate(payloads):
            verify_binary(
                payload,
                binary_hashes[sample]
            )

            restored = restore(payload)

            check(
                semantic_fingerprint(restored)
                == original,
                f"{identity}: sample {sample} semantics"
            )

            check(
                state["actual_evidence"](
                    restored,
                    state["calibration"]
                ) == record["actual_calibrations"],
                f"{identity}: sample {sample} calibration"
            )

            check(
                ss.signatures_match(
                    state["references"][record["group"]],
                    ss.preparation_signature(restored)
                ),
                f"{identity}: sample {sample} preparation"
            )

            validation = ss.validate_measurement_observables(
                restored,
                state["backend"].target,
                record["selected"],
                record["setting"]
            )

            check(
                validation["preparation_state_verified"]
                and validation["measurement_locality_verified"]
                and validation["measurement_observables_verified"],
                f"{identity}: sample {sample} safeguards"
            )

        check(
            semantic_fingerprint(circuit) == original,
            f"{identity}: original circuit unchanged"
        )

        entry = {
            "submission_index": index,
            "group": record["group"],
            "setting": record["setting"],
            "submission_record_sha256": digest(
                canonical_json(record)
            ),
            "semantic_sha256": original,
            "binary_sha256": binary_hashes[0],
            "binary_size": len(payloads[0]),
            "distinct_binary_samples": len(
                set(binary_hashes)
            )
        }

        evidence.append(entry)

        print(
            "DUAL EVIDENCE:",
            json.dumps(entry, sort_keys=True)
        )

    print()
    print("=== ADVERSARIAL FINGERPRINT TESTS ===")

    first = circuits[0]
    first_hash = original_hashes[0]

    payload = serialize(first)
    binary_hash = digest(payload)

    altered = bytearray(payload)
    altered[-1] ^= 1

    rejected(
        lambda: verify_binary(
            bytes(altered), binary_hash
        ),
        "Binary fingerprint mismatch"
    )

    changed = first.copy()
    changed.x(records[0]["selected"][0])

    rejected(
        lambda: verify_semantics(
            changed, first_hash
        ),
        "Semantic fingerprint mismatch"
    )

    changed = first.copy()
    changed.global_phase += 0.125

    rejected(
        lambda: verify_semantics(
            changed, first_hash
        ),
        "Semantic fingerprint mismatch"
    )

    changed = first.copy()
    changed.metadata = {
        "diagnostic_alteration": True
    }

    rejected(
        lambda: verify_semantics(
            changed, first_hash
        ),
        "Semantic fingerprint mismatch"
    )

    changed = first.copy()
    changed._layout = None

    rejected(
        lambda: semantic_fingerprint(changed),
        "Missing physical layout"
    )

    renamed = first.copy()
    renamed.name = "diagnostic_renamed_circuit"

    check(
        semantic_fingerprint(renamed) == first_hash,
        "Generated circuit name excluded from semantics"
    )

    check(
        len(evidence) == 45,
        "Complete fingerprint evidence inventory"
    )

    check(
        len({
            (item["group"], item["setting"])
            for item in evidence
        }) == 45,
        "Unique group and setting identities"
    )

    check(
        all(
            semantic_fingerprint(circuit) == fingerprint
            for circuit, fingerprint in zip(
                circuits, original_hashes
            )
        ),
        "All original circuits remain unchanged"
    )

    check(
        json.loads(canonical_json(evidence))
        == evidence,
        "Fingerprint evidence JSON roundtrip"
    )

    semantic_inventory = [
        {
            "submission_index": item["submission_index"],
            "group": item["group"],
            "setting": item["setting"],
            "submission_record_sha256":
                item["submission_record_sha256"],
            "semantic_sha256": item["semantic_sha256"]
        }
        for item in evidence
    ]

    print()
    print(
        "Semantic inventory SHA256:",
        digest(canonical_json(semantic_inventory))
    )

    print(
        "Sample binary evidence SHA256:",
        digest(canonical_json(evidence))
    )

    require(
        len(checks) == 685,
        f"Unexpected check count: {len(checks)}"
    )

finally:
    print()
    print("=== FINAL PROTECTED FILE INTEGRITY ===")

    for path, fingerprint in protected.items():
        require(
            digest(path.read_bytes()) == fingerprint,
            f"Protected file changed: {path}"
        )

        print(
            "DUAL UNCHANGED:",
            path.relative_to(root).as_posix()
        )

    require(
        digest(state["archive"].read_bytes())
        == state["archive_pin"],
        "Historical archive changed"
    )

print()
print("=== STEP 143A.3F.7B.2 FINAL SUMMARY ===")
print("Inherited integration checks: 200/200")
print(f"Dual fingerprint checks: {len(checks)}/685")
print("Compiled circuits: 45/45")
print("Restored circuit samples: 135/135")
print("Adversarial rejections: 5/5")
print("Generated name independence: PASS")
print(
    "Circuits exhibiting binary variation:",
    binary_variations
)
print("Original circuits unchanged: 45/45")
print("Protected files unchanged: 207/207")
print("Historical archive unchanged: PASS")
print("Existing source modifications: 0")
print("Files intentionally created: 0")
print("Hardware jobs submitted: 0")
print("DUAL FINGERPRINT PROTOTYPE: PASS")
