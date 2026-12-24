import ast
import copy
import hashlib
import io
import json
import math
import platform
import runpy
from pathlib import Path
from datetime import datetime, timezone
from importlib.metadata import version

from qiskit import qpy
import smartselect_v040_core as ss

root = Path.cwd()

print("=== STEP 143A.3F.8B - PLAN PROTOTYPE ===")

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

checks = []

def check(condition, message):
    require(condition, message)
    checks.append(message)
    print(f"PLAN PASS {len(checks):03d}: {message}")

def rejected(action, expected):
    try:
        action()
    except RuntimeError as error:
        require(str(error) == expected, str(error))
        check(True, f"Expected rejection: {expected}")
    else:
        raise RuntimeError("Unexpected acceptance")

pins = {
    "smartselect_v040_core.py":
        "cf1aadc5c15de369924a6521411b7b024a4c262d02f604ccdedcf9868097d62b",
    "tests/test_compiled_submission_original.py":
        "bb5feb1338c129a3461c0c9eef42abf931067de09bdb54ed553e80bf1b0bbffb",
    "tests/test_dual_fingerprint_original.py":
        "d60adbdf20983957ff8d8e8c4a0d655fa6ed7e427a07e454171e6539fc2f364a",
}

protected = {}

for name, expected in pins.items():
    path = root / name
    raw = path.read_bytes()
    require(digest(raw) == expected, name)

    protected[path] = raw

    sidecar = path.with_suffix(".sha256")
    protected[sidecar] = sidecar.read_bytes()

    require(
        protected[sidecar].decode("ascii").split()[0]
        == expected,
        f"Sidecar mismatch: {name}"
    )

    print("PINNED SOURCE MATCH:", name)

try:
    print("\n=== REPRODUCE COMPILED CIRCUITS ===")

    compiled = runpy.run_path(
        str(root / "tests/test_compiled_submission_original.py"),
        run_name="__main__"
    )

    ordered = compiled["ordered"]

    check(len(ordered) == 45, "Compiled inventory available")

    print("\n=== LOAD EXACT FINGERPRINT FUNCTIONS ===")

    source = protected[
        root / "tests/test_dual_fingerprint_original.py"
    ].decode("utf-8")

    requested = (
        "serialize",
        "restore",
        "finite_number",
        "register_manifest",
        "semantic_manifest",
        "semantic_fingerprint",
        "verify_binary",
        "verify_semantics"
    )

    namespace = {
        "ss": ss,
        "io": io,
        "qpy": qpy,
        "math": math,
        "require": require,
        "digest": digest,
        "canonical_json": canonical_json
    }

    nodes = {
        node.name: node
        for node in ast.parse(source).body
        if isinstance(node, ast.FunctionDef)
    }

    for name in requested:
        exact = ast.get_source_segment(source, nodes[name])
        exec(compile(exact, name, "exec"), namespace)
        print("EXACT FUNCTION LOADED:", name)

    check(
        all(callable(namespace[n]) for n in requested),
        "Eight exact fingerprint functions loaded"
    )

    serialize = namespace["serialize"]
    restore = namespace["restore"]
    semantic_fingerprint = namespace["semantic_fingerprint"]
    verify_binary = namespace["verify_binary"]
    verify_semantics = namespace["verify_semantics"]

    GROUPS = (
        "default", "best", "worst", "native",
        "random_01", "random_02", "random_03",
        "random_04", "random_05"
    )

    SETTINGS = tuple(ss.SETTINGS)

    expected_identities = {
        (g, s) for g in GROUPS for s in SETTINGS
    }

    def build_plan(ordered):
        require(len(ordered) == 45, "Invalid circuit inventory")

        records = []
        artifacts = {}

        for index, (record, circuit) in enumerate(ordered):
            require(
                record["submission_index"] == index,
                "Submission index mismatch"
            )

            payload = serialize(circuit)
            semantic_hash = semantic_fingerprint(circuit)

            filename = f"circuit_{index:03d}.qpy"

            evidence = copy.deepcopy(record)

            evidence["artifact"] = {
                "filename": filename,
                "bytes": len(payload),
                "binary_sha256": digest(payload),
                "semantic_sha256": semantic_hash
            }

            artifacts[filename] = payload
            records.append(evidence)

        plan = {
            "schema": "qnoid-experiment-plan-v1",
            "experiment": "012",
            "software_version": "0.4.0",
            "execution_mode": "synthetic_prototype",
            "hardware_authorized": False,
            "created_utc": datetime.now(
                timezone.utc
            ).isoformat(),
            "backend": "synthetic_generic_backend_v2",
            "selection_seed": 5012,
            "submission_seed": 15012,
            "transpiler_seed": 7,
            "shots_per_circuit": 1000,
            "circuit_count": 45,
            "total_planned_shots": 45000,
            "qpy_version": 18,
            "python_version": platform.python_version(),
            "packages": {
                name: version(name)
                for name in (
                    "qiskit",
                    "qiskit-ibm-runtime",
                    "numpy",
                    "scipy"
                )
            },
            "source_sha256": dict(pins),
            "groups": list(GROUPS),
            "settings": list(SETTINGS),
            "statistics": {
                "method": "Clopper-Pearson",
                "family_size": 45,
                "family_alpha": 0.05,
                "local_alpha": 0.05 / 45,
                "multiple_comparison_method": "Bonferroni",
                "entanglement_threshold": 0.5,
                "fidelity_weights": {
                    "ZZZ": 0.5,
                    "XXX": 0.25,
                    "XYY": 0.25,
                    "YXY": 0.25,
                    "YYX": 0.25
                },
                "fidelity_offset": -0.5
            },
            "calibration_sha256":
                records[0]["calibration_sha256"],
            "submission_order": records,
            "submission_evidence_sha256": digest(
                canonical_json(
                    [r for r, c in ordered]
                )
            ),
            "limitations": [
                "Synthetic prototype; no hardware measurements.",
                "Ranking is a calibration-based heuristic.",
                "Named comparison groups may overlap.",
                "Random controls are conditional on sampled chains.",
                "Native layout discovery followed by fixed compilation.",
                "Confidence intervals assume binomial shot marginals.",
                "Trusted local measurement observables are assumed.",
                "Submission order does not guarantee execution order.",
                "Fingerprints do not authenticate quantum provenance."
            ]
        }

        return plan, artifacts

    def validate_plan(plan, artifacts, expected_hash):
        require(
            digest(canonical_json(plan)) == expected_hash,
            "Plan fingerprint mismatch"
        )

        require(
            plan["execution_mode"] == "synthetic_prototype"
            and plan["hardware_authorized"] is False,
            "Invalid execution authorization"
        )

        require(
            type(plan["shots_per_circuit"]) is int
            and plan["shots_per_circuit"] == 1000
            and plan["circuit_count"] == 45
            and plan["total_planned_shots"] == 45000,
            "Invalid shot configuration"
        )

        records = plan["submission_order"]

        require(len(records) == 45, "Invalid circuit inventory")

        require(
            {
                (r["group"], r["setting"])
                for r in records
            } == expected_identities,
            "Invalid circuit identities"
        )

        expected_files = {
            f"circuit_{i:03d}.qpy"
            for i in range(45)
        }

        require(
            set(artifacts) == expected_files,
            "Artifact inventory mismatch"
        )

        original_records = []
        restored_circuits = []

        for index, record in enumerate(records):
            require(
                record["submission_index"] == index,
                "Submission index mismatch"
            )

            require(
                record["calibration_sha256"]
                == plan["calibration_sha256"],
                "Calibration binding mismatch"
            )

            evidence = copy.deepcopy(record)
            artifact = evidence.pop("artifact")
            original_records.append(evidence)

            require(
                artifact["filename"]
                == f"circuit_{index:03d}.qpy",
                "Artifact filename mismatch"
            )

            payload = artifacts[artifact["filename"]]

            require(
                len(payload) == artifact["bytes"],
                "Artifact size mismatch"
            )

            verify_binary(
                payload, artifact["binary_sha256"]
            )

            circuit = restore(payload)

            verify_semantics(
                circuit, artifact["semantic_sha256"]
            )

            require(
                list(ss.initial_mapping(circuit))
                == record["selected"]
                and list(ss.final_mapping(circuit))
                == record["selected"],
                "Restored layout mismatch"
            )

            restored_circuits.append(circuit)

        require(
            digest(canonical_json(original_records))
            == plan["submission_evidence_sha256"],
            "Submission evidence fingerprint mismatch"
        )

        return restored_circuits

    print("\n=== BUILD IN-MEMORY PLAN ===")

    plan, artifacts = build_plan(ordered)
    plan_hash = digest(canonical_json(plan))

    restored = validate_plan(
        plan, artifacts, plan_hash
    )

    check(len(restored) == 45, "All 45 artifacts restored")

    check(
        len(artifacts) == 45,
        "Complete binary artifact inventory"
    )

    check(
        plan["submission_evidence_sha256"] ==
        "b04418a32ac637caa653549ede4b63919adbd297f18dd8ef981d6bca31c54c52",
        "Historical submission fingerprint reproduced"
    )

    check(
        plan["calibration_sha256"] ==
        "74fd2cbf15b5f3123e63d72a07dff03329a94b651a23036cb24e0c24ea07ccd4",
        "Historical calibration fingerprint reproduced"
    )

    roundtrip = json.loads(canonical_json(plan))

    check(
        canonical_json(roundtrip) == canonical_json(plan),
        "Canonical plan JSON roundtrip"
    )

    for index, (record, circuit) in enumerate(ordered):
        check(
            semantic_fingerprint(restored[index])
            == semantic_fingerprint(circuit),
            f"Submission {index:02d}: original semantics preserved"
        )

    print("\n=== ADVERSARIAL PLAN VALIDATION ===")

    altered = copy.deepcopy(plan)
    altered["shots_per_circuit"] = 999

    rejected(
        lambda: validate_plan(
            altered, artifacts, plan_hash
        ),
        "Plan fingerprint mismatch"
    )

    rejected(
        lambda: validate_plan(
            altered, artifacts,
            digest(canonical_json(altered))
        ),
        "Invalid shot configuration"
    )

    altered = copy.deepcopy(plan)
    altered["hardware_authorized"] = True

    rejected(
        lambda: validate_plan(
            altered, artifacts,
            digest(canonical_json(altered))
        ),
        "Invalid execution authorization"
    )

    missing = dict(artifacts)
    missing.pop("circuit_000.qpy")

    rejected(
        lambda: validate_plan(plan, missing, plan_hash),
        "Artifact inventory mismatch"
    )

    corrupted = dict(artifacts)
    payload = corrupted["circuit_000.qpy"]

    corrupted["circuit_000.qpy"] = (
        bytes([payload[0] ^ 1]) + payload[1:]
    )

    rejected(
        lambda: validate_plan(
            plan, corrupted, plan_hash
        ),
        "Binary fingerprint mismatch"
    )

    altered = copy.deepcopy(plan)
    altered["submission_order"][0]["submission_index"] = 1

    rejected(
        lambda: validate_plan(
            altered, artifacts,
            digest(canonical_json(altered))
        ),
        "Submission index mismatch"
    )

    altered = copy.deepcopy(plan)
    altered["submission_order"][0]["calibration_sha256"] = "0" * 64

    rejected(
        lambda: validate_plan(
            altered, artifacts,
            digest(canonical_json(altered))
        ),
        "Calibration binding mismatch"
    )

    altered = copy.deepcopy(plan)
    altered["submission_order"][0]["artifact"]["semantic_sha256"] = "0" * 64

    rejected(
        lambda: validate_plan(
            altered, artifacts,
            digest(canonical_json(altered))
        ),
        "Semantic fingerprint mismatch"
    )

    altered = copy.deepcopy(plan)
    altered["submission_evidence_sha256"] = "0" * 64

    rejected(
        lambda: validate_plan(
            altered, artifacts,
            digest(canonical_json(altered))
        ),
        "Submission evidence fingerprint mismatch"
    )

    check(
        digest(canonical_json(plan)) == plan_hash,
        "Original plan remains unchanged"
    )

    print("\n=== COMPLETE PLAN EVIDENCE ===")
    print(json.dumps(plan, indent=2, sort_keys=True, allow_nan=False))

    print("\nPlan SHA256:", plan_hash)
    print("Canonical plan bytes:", len(canonical_json(plan)))
    print("Binary artifacts:", len(artifacts))
    print("Total binary bytes:", sum(map(len, artifacts.values())))

finally:
    print("\n=== PROTECTED SOURCE POSTFLIGHT ===")

    for path, raw in protected.items():
        require(
            path.read_bytes() == raw,
            f"Protected source changed: {path}"
        )
        print("UNCHANGED:", path.relative_to(root))

print("\n=== STEP 143A.3F.8B FINAL SUMMARY ===")
print("Plan checks passed:", len(checks))
print("Adversarial rejection cases: 9/9")
print("Circuit artifacts validated: 45/45")
print("Protected source files unchanged: 6/6")
print("Permanent files intentionally created: 0")
print("Hardware jobs submitted: 0")
print("PLAN INTEGRATION PROTOTYPE: PASS")
