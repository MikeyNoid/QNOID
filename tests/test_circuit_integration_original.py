import ast
import hashlib
import json
import math
import zipfile
from pathlib import Path

from qiskit.providers.fake_provider import GenericBackendV2
from qiskit.transpiler.preset_passmanagers import (
    generate_preset_pass_manager
)

print("=== STEP 143A.3F.4A - CIRCUIT COMPILATION INTEGRATION ===")

def require(condition, message):
    if not condition:
        raise RuntimeError(message)

def digest(data):
    return hashlib.sha256(data).hexdigest()

root = Path.cwd().resolve()
archive = Path.home() / "Downloads" / "QNOID-main (20).zip"

archive_pin = "dd2c2b20fddce8cd45ee07b6fba1d9eabfd950b358d7b94cabfac3db757dd35e"

require(
    root == (Path.home() / "QNOID").resolve(),
    "Unexpected repository location"
)

require(
    digest(archive.read_bytes()) == archive_pin,
    "Historical archive mismatch"
)

protected = {}

print()
print("=== HISTORICAL PREFLIGHT ===")

with zipfile.ZipFile(archive) as z:
    for entry in z.infolist():
        if entry.is_dir():
            continue

        relative = Path(*Path(entry.filename).parts[1:])
        path = (root / relative).resolve()

        require(
            path.is_relative_to(root),
            "Unsafe historical path"
        )

        require(
            path not in protected,
            "Duplicate historical path"
        )

        fingerprint = digest(z.read(entry))

        require(
            digest(path.read_bytes()) == fingerprint,
            f"Historical mismatch: {relative}"
        )

        protected[path] = fingerprint
        print("PREFLIGHT PASS:", relative.as_posix())

require(len(protected) == 159,
        "Historical inventory mismatch")

names = [
    "tests/test_ghz_methodology_original.py",
    "tests/test_three_qubit_ranking_original.py",
    "tests/test_ghz_statistics_original.py",
    "tests/test_ghz_statistics_corrected.py",
    "tests/test_native_optimisation_original.py",
    "tests/test_preparation_consistency_extension.py",
    "tests/test_preparation_consistency_combined.py",
    "tests/test_ghz_boundary_statistics_original.py",
    "smartselect_v040_foundation.py",
    "tests/test_compressed_circuit_original.py",
    "tests/test_native_preparation_diagnostics.py",
    "tests/test_compressed_circuit_corrected.py",
    "tests/test_raw_measurement_original.py",
    "tests/test_circuit_safeguards_original.py",
    "tests/test_pauli_observables_original.py",
    "tests/test_pauli_observables_corrected.py",
    "smartselect_v040_core.py",
    "tests/test_permanent_core_regression_original.py",
    "tests/test_group_selection_original.py",
    "tests/test_calibration_extraction_original.py",
    "tests/test_calibration_extraction_corrected.py"
]

print()
print("=== PRESERVED SOURCE PREFLIGHT ===")

for name in names:
    path = root / name
    sidecar = path.with_suffix(".sha256")

    for item in (path, sidecar):
        require(not item.is_symlink(),
                f"Unexpected symlink: {item}")

        require(item.resolve().is_relative_to(root),
                f"Unsafe source path: {item}")

        require(item not in protected,
                f"Protected path overlap: {item}")

    fingerprint = digest(path.read_bytes())
    sidecar_data = sidecar.read_bytes()

    require(
        sidecar_data ==
        f"{fingerprint}  {path.name}\n".encode("ascii"),
        f"Sidecar mismatch: {name}"
    )

    protected[path] = fingerprint
    protected[sidecar] = digest(sidecar_data)

    print("SOURCE AND SIDECAR PASS:", name)

require(len(protected) == 201,
        "Protected inventory mismatch")

pins = {
    "smartselect_v040_core.py":
        "cf1aadc5c15de369924a6521411b7b024a4c262d02f604ccdedcf9868097d62b",
    "tests/test_group_selection_original.py":
        "70446e9cfb25881ffbc193b70863ef6eb46fe31ce13889ca631fc916daa3aaad",
    "tests/test_calibration_extraction_corrected.py":
        "433a73b7cc028367f834143ce3c0f83528f6f410281a14cdffc77829ee93f6a9"
}

for name, expected in pins.items():
    require(
        digest((root / name).read_bytes()) == expected,
        f"Pinned source mismatch: {name}"
    )

    print("PINNED FINGERPRINT MATCH:", name)

import smartselect_v040_core as ss

require(
    Path(ss.__file__).resolve()
    == root / "smartselect_v040_core.py",
    "Unexpected scientific core import"
)

def load_exact_functions(name, requested, namespace):
    source = (root / name).read_text(encoding="utf-8")
    tree = ast.parse(source)

    definitions = {
        node.name: node
        for node in tree.body
        if isinstance(node, ast.FunctionDef)
    }

    for function in requested:
        require(
            function in definitions,
            f"Missing preserved function: {function}"
        )

        segment = ast.get_source_segment(
            source,
            definitions[function]
        )

        require(segment is not None,
                "Function source extraction failed")

        exec(
            compile(segment, name, "exec"),
            namespace
        )

        print(
            "EXACT FUNCTION LOADED:",
            function,
            digest(segment.encode("utf-8"))
        )

    return namespace

print()
print("=== EXACT VALIDATED COMPONENT LOADING ===")

namespace = {
    "ss": ss,
    "require": require,
    "digest": digest,
    "json": json,
    "math": math
}

load_exact_functions(
    "tests/test_group_selection_original.py",
    ["canonical", "select_groups"],
    namespace
)

load_exact_functions(
    "tests/test_calibration_extraction_corrected.py",
    [
        "valid_physical_index",
        "calibration_fingerprint",
        "extract_calibrations"
    ],
    namespace
)

extract_calibrations = namespace["extract_calibrations"]
select_groups = namespace["select_groups"]
canonical = namespace["canonical"]

def compile_setting(backend, setting, level, selected=None):
    options = {
        "backend": backend,
        "optimization_level": level,
        "seed_transpiler": 7
    }

    if selected is not None:
        options["initial_layout"] = list(selected)

    manager = generate_preset_pass_manager(**options)

    return manager.run(ss.measured_ghz(setting))

def actual_calibration_evidence(circuit, calibration):
    readout = calibration["readout"]
    directional = calibration["directional_cz"]

    cz_records = []
    measurement_records = []

    for position, instruction in enumerate(circuit.data):
        operation = instruction.operation.name

        qargs = tuple(
            circuit.find_bit(q).index
            for q in instruction.qubits
        )

        if operation == "cz":
            require(
                qargs in directional,
                f"Missing directional CZ calibration: {qargs}"
            )

            error = directional[qargs]

            require(
                ss.valid_error(error),
                f"Invalid directional CZ calibration: {qargs}"
            )

            cz_records.append({
                "instruction_index": position,
                "physical_qubits": list(qargs),
                "error": float(error)
            })

        elif operation == "measure":
            require(
                len(qargs) == 1,
                "Unexpected measurement arity"
            )

            q = qargs[0]

            require(
                q in readout,
                f"Missing readout calibration: {q}"
            )

            error = readout[q]

            require(
                ss.valid_error(error),
                f"Invalid readout calibration: {q}"
            )

            measurement_records.append({
                "instruction_index": position,
                "physical_qubit": q,
                "error": float(error)
            })

    require(len(cz_records) >= 2,
            "Insufficient compiled CZ gates")

    require(len(measurement_records) == 3,
            "Unexpected measurement inventory")

    return {
        "directional_cz": cz_records,
        "readout": measurement_records,
        "cz_error_sum": math.fsum(
            row["error"] for row in cz_records
        ),
        "readout_error_sum": math.fsum(
            row["error"] for row in measurement_records
        )
    }

checks = []

def check(condition, description):
    require(condition, description)
    checks.append(description)
    print(f"PASS {len(checks):03d}: {description}")

def rejected(function, expected, description):
    try:
        function()
    except RuntimeError as error:
        require(
            str(error) == expected,
            f"Unexpected rejection: {error}"
        )

        check(True, description)
    else:
        raise RuntimeError(
            f"Expected rejection missing: {description}"
        )

try:
    print()
    print("=== SYNTHETIC BACKEND AND GROUP DISCOVERY ===")

    edges = [
        edge
        for i in range(19)
        for edge in ([i, i + 1], [i + 1, i])
    ]

    backend = GenericBackendV2(
        num_qubits=20,
        basis_gates=["id", "rz", "sx", "x", "cz"],
        coupling_map=edges,
        seed=5012,
        noise_info=True
    )

    calibration = extract_calibrations(backend.target)

    ranks = ss.rank_chains(
        calibration["readout"],
        calibration["directional_cz"]
    )

    check(len(calibration["readout"]) == 20,
          "Readout calibration inventory")

    check(len(calibration["directional_cz"]) == 38,
          "Directional CZ calibration inventory")

    check(len(ranks) == 18,
          "Eligible ranked chain inventory")

    default_discovery = compile_setting(
        backend, "ZZZ", 1
    )

    native_discovery = compile_setting(
        backend, "ZZZ", 3
    )

    default = list(ss.initial_mapping(default_discovery))
    native = list(ss.initial_mapping(native_discovery))

    print("Default discovered layout:", default)
    print("Native discovered layout:", native)

    groups, overlaps, excluded = select_groups(
        ranks, default, native, 5012
    )

    expected_groups = {
        "default",
        "best",
        "worst",
        "native",
        "random_01",
        "random_02",
        "random_03",
        "random_04",
        "random_05"
    }

    check(set(groups) == expected_groups,
          "All nine comparison groups present")

    print("Group layouts:", groups)
    print("Named group overlaps:", overlaps)
    print("Excluded random identities:", excluded)
    print("Calibration SHA256:", calibration["sha256"])

    print()
    print("=== COMPLETE CIRCUIT COMPILATION ===")

    records = []
    compiled_circuits = []

    for group, selected in groups.items():
        selected = list(selected)
        level = 3 if group == "native" else 1
        reference = None

        for setting in ss.SETTINGS:
            circuit = compile_setting(
                backend,
                setting,
                level,
                selected
            )

            label = f"{group}/{setting}"

            validation = ss.validate_measurement_observables(
                circuit,
                backend.target,
                selected,
                setting
            )

            check(
                validation["preparation_state_verified"]
                and validation["measurement_locality_verified"]
                and validation["measurement_observables_verified"],
                f"{label}: scientific circuit safeguards"
            )

            check(
                list(ss.initial_mapping(circuit)) == selected
                and list(ss.final_mapping(circuit)) == selected,
                f"{label}: physical layout preserved"
            )

            signature = ss.preparation_signature(circuit)

            if reference is None:
                reference = signature

            check(
                ss.signatures_match(reference, signature),
                f"{label}: preparation consistency"
            )

            evidence = actual_calibration_evidence(
                circuit,
                calibration
            )

            check(
                all(
                    row["error"] ==
                    calibration["directional_cz"][
                        tuple(row["physical_qubits"])
                    ]
                    for row in evidence["directional_cz"]
                ),
                f"{label}: exact directional calibration evidence"
            )

            check(
                sorted(
                    row["physical_qubit"]
                    for row in evidence["readout"]
                ) == sorted(selected),
                f"{label}: readout calibration evidence"
            )

            records.append({
                "group": group,
                "setting": setting,
                "selected": selected,
                "optimization_level": level,
                "calibration_sha256": calibration["sha256"],
                "actual_calibrations": evidence
            })

            compiled_circuits.append(circuit)

            print(
                "CIRCUIT EVIDENCE:",
                json.dumps(records[-1], sort_keys=True)
            )

    check(len(records) == 45,
          "All 45 circuit records generated")

    check(
        len({
            (row["group"], row["setting"])
            for row in records
        }) == 45,
        "All group and setting identities unique"
    )

    check(
        all(
            sum(row["group"] == group for row in records) == 5
            for group in groups
        ),
        "Five measurement settings per group"
    )

    check(
        all(
            row["calibration_sha256"] == calibration["sha256"]
            for row in records
        ),
        "All circuits linked to the same calibration snapshot"
    )

    print()
    print("=== ADVERSARIAL CALIBRATION EVIDENCE TESTS ===")

    circuit = compiled_circuits[0]
    evidence = records[0]["actual_calibrations"]

    pair = tuple(
        evidence["directional_cz"][0]["physical_qubits"]
    )

    q = evidence["readout"][0]["physical_qubit"]

    missing_direction = {
        "readout": dict(calibration["readout"]),
        "directional_cz": dict(calibration["directional_cz"])
    }

    del missing_direction["directional_cz"][pair]

    require(
        pair[::-1] in missing_direction["directional_cz"],
        "Reverse-direction adversarial control unavailable"
    )

    rejected(
        lambda: actual_calibration_evidence(
            circuit, missing_direction
        ),
        f"Missing directional CZ calibration: {pair}",
        "Missing direction rejected despite reverse calibration"
    )

    invalid_direction = {
        "readout": dict(calibration["readout"]),
        "directional_cz": dict(calibration["directional_cz"])
    }

    invalid_direction["directional_cz"][pair] = float("nan")

    rejected(
        lambda: actual_calibration_evidence(
            circuit, invalid_direction
        ),
        f"Invalid directional CZ calibration: {pair}",
        "Non-finite directional error rejected"
    )

    missing_readout = {
        "readout": dict(calibration["readout"]),
        "directional_cz": dict(calibration["directional_cz"])
    }

    del missing_readout["readout"][q]

    rejected(
        lambda: actual_calibration_evidence(
            circuit, missing_readout
        ),
        f"Missing readout calibration: {q}",
        "Missing readout calibration rejected"
    )

    invalid_readout = {
        "readout": dict(calibration["readout"]),
        "directional_cz": dict(calibration["directional_cz"])
    }

    invalid_readout["readout"][q] = -0.01

    rejected(
        lambda: actual_calibration_evidence(
            circuit, invalid_readout
        ),
        f"Invalid readout calibration: {q}",
        "Invalid readout calibration rejected"
    )

    encoded = json.dumps(
        records,
        sort_keys=True,
        separators=(",", ":"),
        allow_nan=False
    ).encode("utf-8")

    check(
        json.loads(encoded) == records,
        "Complete circuit evidence JSON round trip"
    )

    print("Circuit evidence SHA256:", digest(encoded))

    expected_checks = 4 + (45 * 5) + 4 + 4 + 1

    require(
        len(checks) == expected_checks,
        f"Unexpected check inventory: {len(checks)}"
    )

finally:
    print()
    print("=== FINAL PROTECTED FILE INTEGRITY ===")

    for path, expected in protected.items():
        require(
            digest(path.read_bytes()) == expected,
            f"Protected file changed: {path}"
        )

        print(
            "UNCHANGED:",
            path.relative_to(root).as_posix()
        )

    require(
        digest(archive.read_bytes()) == archive_pin,
        "Historical archive changed"
    )

print()
print("=== STEP 143A.3F.4A FINAL SUMMARY ===")
print("Exact preserved functions loaded: 5/5")
print("Comparison groups:", len(groups))
print("Compiled circuits:", len(records))
print("Measurement settings per group: 5")
print("Integration checks:", f"{len(checks)}/{expected_checks}")
print("Adversarial calibration rejections: 4/4")
print("Planned hardware measurements:", len(records) * 1000)
print("Protected files unchanged: 201/201")
print("Historical archive unchanged: PASS")
print("Existing scientific source modifications: 0")
print("Files intentionally created: 0")
print("Hardware jobs submitted: 0")
print("CIRCUIT COMPILATION INTEGRATION: PASS")
