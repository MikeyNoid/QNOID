import ast
import copy
import hashlib
import json
import math
import random
import zipfile
from pathlib import Path

from qiskit.providers.fake_provider import GenericBackendV2
from qiskit.transpiler.preset_passmanagers import (
    generate_preset_pass_manager
)

print("=== STEP 143A.3F.6B - COMPILED SUBMISSION INTEGRATION ===")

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

        expected = digest(z.read(entry))

        require(
            digest(path.read_bytes()) == expected,
            f"Historical mismatch: {relative}"
        )

        protected[path] = expected

        print("PREFLIGHT PASS:", relative.as_posix())

require(len(protected) == 159,
        "Historical inventory mismatch")

pins = {
    "smartselect_v040_core.py":
        "cf1aadc5c15de369924a6521411b7b024a4c262d02f604ccdedcf9868097d62b",
    "tests/test_group_selection_original.py":
        "70446e9cfb25881ffbc193b70863ef6eb46fe31ce13889ca631fc916daa3aaad",
    "tests/test_calibration_extraction_corrected.py":
        "433a73b7cc028367f834143ce3c0f83528f6f410281a14cdffc77829ee93f6a9",
    "tests/test_circuit_integration_original.py":
        "bc5806880acdca4a83b3507cc44672ed69f41891d948255a79de1d369e683fb4",
    "tests/test_experiment_planning_original.py":
        "bb8e0e46722d0c3e5463a9ecee8292b620417eb3d44e62e256dbae71791028b6"
}

print()
print("=== PINNED SOURCE VALIDATION ===")

for name, expected in pins.items():
    require(
        digest((root / name).read_bytes()) == expected,
        f"Pinned source mismatch: {name}"
    )
    print("PINNED FINGERPRINT MATCH:", name)

integration_name = "tests/test_circuit_integration_original.py"
planning_name = "tests/test_experiment_planning_original.py"

integration_source = (
    root / integration_name
).read_text(encoding="utf-8")

integration_tree = ast.parse(integration_source)

inventory_nodes = [
    node.value
    for node in integration_tree.body
    if isinstance(node, ast.Assign)
    and any(
        isinstance(target, ast.Name)
        and target.id == "names"
        for target in node.targets
    )
]

require(
    len(inventory_nodes) == 1,
    "Unexpected preserved inventory definition"
)

names = ast.literal_eval(inventory_nodes[0])

require(
    len(names) == 21,
    "Unexpected original source inventory"
)

names = names + [integration_name, planning_name]

require(
    len(names) == len(set(names)) == 23,
    "Duplicate preserved source inventory"
)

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

require(
    len(protected) == 205,
    "Protected inventory mismatch"
)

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
    import smartselect_v040_core as ss

    require(
        Path(ss.__file__).resolve()
        == root / "smartselect_v040_core.py",
        "Unexpected scientific core import"
    )

    GROUPS = (
        "default", "best", "worst", "native",
        "random_01", "random_02", "random_03",
        "random_04", "random_05"
    )

    SETTINGS = tuple(ss.SETTINGS)

    namespace = {
        "ss": ss,
        "require": require,
        "digest": digest,
        "json": json,
        "math": math,
        "random": random,
        "copy": copy,
        "GROUPS": GROUPS,
        "SETTINGS": SETTINGS,
        "generate_preset_pass_manager":
            generate_preset_pass_manager
    }

    loaded = []

    def load_exact(name, requested):
        source = (root / name).read_text(
            encoding="utf-8"
        )

        tree = ast.parse(source)

        for function in requested:
            definitions = [
                node for node in tree.body
                if isinstance(node, ast.FunctionDef)
                and node.name == function
            ]

            require(
                len(definitions) == 1,
                f"Unexpected function definition: {function}"
            )

            segment = ast.get_source_segment(
                source, definitions[0]
            )

            require(
                segment is not None,
                f"Function extraction failed: {function}"
            )

            exec(
                compile(segment, name, "exec"),
                namespace
            )

            loaded.append(function)

            print(
                "EXACT FUNCTION LOADED:",
                function,
                digest(segment.encode("utf-8"))
            )

    print()
    print("=== EXACT COMPONENT LOADING ===")

    load_exact(
        "tests/test_group_selection_original.py",
        ["canonical", "select_groups"]
    )

    load_exact(
        "tests/test_calibration_extraction_corrected.py",
        [
            "valid_physical_index",
            "calibration_fingerprint",
            "extract_calibrations"
        ]
    )

    load_exact(
        integration_name,
        ["compile_setting", "actual_calibration_evidence"]
    )

    load_exact(
        planning_name,
        [
            "canonical_json",
            "build_submission_order",
            "submission_fingerprint"
        ]
    )

    check(
        len(loaded) == len(set(loaded)) == 10,
        "Ten exact preserved functions loaded"
    )

    compile_setting = namespace["compile_setting"]
    extract_calibrations = namespace["extract_calibrations"]
    select_groups = namespace["select_groups"]
    actual_evidence = namespace["actual_calibration_evidence"]
    build_order = namespace["build_submission_order"]
    fingerprint = namespace["submission_fingerprint"]
    canonical_json = namespace["canonical_json"]

    selection_seed = 5012
    submission_seed = 15012
    shots = 1000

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

    default = list(ss.initial_mapping(
        compile_setting(backend, "ZZZ", 1)
    ))

    native = list(ss.initial_mapping(
        compile_setting(backend, "ZZZ", 3)
    ))

    groups, overlaps, excluded = select_groups(
        ranks, default, native, selection_seed
    )

    check(
        set(groups) == set(GROUPS),
        "All nine comparison groups discovered"
    )

    print("Group layouts:", groups)
    print("Named overlaps:", overlaps)
    print("Calibration SHA256:", calibration["sha256"])

    print()
    print("=== COMPILE AND VALIDATE ALL CIRCUITS ===")

    entries = []
    references = {}

    for group, selected in groups.items():
        selected = list(selected)
        level = 3 if group == "native" else 1

        for setting in SETTINGS:
            circuit = compile_setting(
                backend, setting, level, selected
            )

            validation = ss.validate_measurement_observables(
                circuit,
                backend.target,
                selected,
                setting
            )

            label = f"{group}/{setting}"

            check(
                validation["preparation_state_verified"]
                and validation["measurement_locality_verified"]
                and validation["measurement_observables_verified"],
                f"{label}: scientific safeguards"
            )

            check(
                list(ss.initial_mapping(circuit)) == selected
                and list(ss.final_mapping(circuit)) == selected,
                f"{label}: physical layout"
            )

            signature = ss.preparation_signature(circuit)

            if group not in references:
                references[group] = signature

            check(
                ss.signatures_match(
                    references[group], signature
                ),
                f"{label}: preparation consistency"
            )

            evidence = actual_evidence(
                circuit, calibration
            )

            record = {
                "group": group,
                "setting": setting,
                "selected": selected,
                "optimization_level": level,
                "calibration_sha256": calibration["sha256"],
                "actual_calibrations": evidence
            }

            entries.append((record, circuit))

    check(len(entries) == 45,
          "Exactly 45 validated compiled circuits")

    original_records = copy.deepcopy(
        [record for record, circuit in entries]
    )

    original_objects = {
        (record["group"], record["setting"]): circuit
        for record, circuit in entries
    }

    original_evidence = {
        (record["group"], record["setting"]): copy.deepcopy(record)
        for record, circuit in entries
    }

    print()
    print("=== DETERMINISTIC COMPILED SUBMISSION ORDER ===")

    ordered = build_order(entries, submission_seed)

    repeated = build_order(entries, submission_seed)

    reversed_input = build_order(
        list(reversed(entries)), submission_seed
    )

    alternative = build_order(
        entries, submission_seed + 1
    )

    check(
        len(ordered) == 45,
        "Exactly 45 ordered circuit entries"
    )

    check(
        [record["submission_index"]
         for record, circuit in ordered] == list(range(45)),
        "Sequential submission indices"
    )

    check(
        len({id(circuit) for record, circuit in ordered}) == 45,
        "All 45 distinct circuit objects retained"
    )

    check(
        fingerprint(ordered) == fingerprint(repeated),
        "Repeated seed reproduces submission fingerprint"
    )

    check(
        fingerprint(ordered) == fingerprint(reversed_input),
        "Input order does not affect submission fingerprint"
    )

    check(
        fingerprint(ordered) != fingerprint(alternative),
        "Alternative seed changes submission fingerprint"
    )

    check(
        [record for record, circuit in entries]
        == original_records,
        "Original evidence records remain unchanged"
    )

    def validate_binding(record, circuit, index):
        identity = (
            record["group"], record["setting"]
        )

        require(
            record["submission_index"] == index,
            "Incorrect submission index"
        )

        require(
            identity in original_objects,
            "Unknown circuit identity"
        )

        require(
            circuit is original_objects[identity],
            "Circuit object identity mismatch"
        )

        expected = copy.deepcopy(
            original_evidence[identity]
        )

        expected["submission_index"] = index

        require(
            record == expected,
            "Circuit evidence mismatch"
        )

        selected = record["selected"]

        require(
            list(ss.initial_mapping(circuit)) == selected
            and list(ss.final_mapping(circuit)) == selected,
            "Submission layout mismatch"
        )

        validation = ss.validate_measurement_observables(
            circuit,
            backend.target,
            selected,
            record["setting"]
        )

        require(
            validation["preparation_state_verified"]
            and validation["measurement_locality_verified"]
            and validation["measurement_observables_verified"],
            "Submission scientific safeguards failed"
        )

        require(
            ss.signatures_match(
                references[record["group"]],
                ss.preparation_signature(circuit)
            ),
            "Submission preparation mismatch"
        )

        require(
            actual_evidence(circuit, calibration)
            == record["actual_calibrations"],
            "Submission calibration evidence mismatch"
        )

        return True

    print()
    print("=== POST-ORDER CIRCUIT BINDING VALIDATION ===")

    for index, (record, circuit) in enumerate(ordered):
        check(
            validate_binding(record, circuit, index),
            f"Submission {index:02d}: "
            f"{record['group']}/{record['setting']} "
            "complete binding validation"
        )

        print(
            "SUBMISSION EVIDENCE:",
            json.dumps(record, sort_keys=True)
        )

    submission_circuits = [
        circuit for record, circuit in ordered
    ]

    submission_records = [
        record for record, circuit in ordered
    ]

    check(
        all(
            submission_circuits[index]
            is ordered[index][1]
            and submission_records[index]
            is ordered[index][0]
            for index in range(45)
        ),
        "Submission arrays preserve exact circuit-record alignment"
    )

    check(
        len(submission_circuits) * shots == 45000,
        "Planned measurement inventory"
    )

    encoded = canonical_json(submission_records)

    check(
        json.loads(encoded) == submission_records,
        "Complete ordered evidence JSON round trip"
    )

    check(
        digest(encoded) == fingerprint(ordered),
        "Independent submission fingerprint calculation"
    )

    print()
    print("=== ADVERSARIAL SUBMISSION BINDING TESTS ===")

    first_record, first_circuit = ordered[0]
    second_record, second_circuit = ordered[1]

    rejected(
        lambda: validate_binding(
            first_record, second_circuit, 0
        ),
        "Circuit object identity mismatch",
        "Swapped circuit object rejected"
    )

    wrong_index = copy.deepcopy(first_record)
    wrong_index["submission_index"] = 1

    rejected(
        lambda: validate_binding(
            wrong_index, first_circuit, 0
        ),
        "Incorrect submission index",
        "Altered submission index rejected"
    )

    wrong_layout = copy.deepcopy(first_record)
    wrong_layout["selected"] = list(
        reversed(wrong_layout["selected"])
    )

    rejected(
        lambda: validate_binding(
            wrong_layout, first_circuit, 0
        ),
        "Circuit evidence mismatch",
        "Altered physical layout evidence rejected"
    )

    wrong_calibration = copy.deepcopy(first_record)
    wrong_calibration["calibration_sha256"] = "0" * 64

    rejected(
        lambda: validate_binding(
            wrong_calibration, first_circuit, 0
        ),
        "Circuit evidence mismatch",
        "Altered calibration fingerprint rejected"
    )

    wrong_setting = copy.deepcopy(first_record)
    wrong_setting["setting"] = next(
        setting for setting in SETTINGS
        if setting != first_record["setting"]
    )

    rejected(
        lambda: validate_binding(
            wrong_setting, first_circuit, 0
        ),
        "Circuit object identity mismatch",
        "Altered measurement setting rejected"
    )

    check(
        fingerprint(ordered) == digest(encoded),
        "Original submission evidence unchanged after adversarial tests"
    )

    expected_checks = (
        2 + 45 * 3 + 1 + 7 + 45 + 4 + 5 + 1
    )

    require(
        len(checks) == expected_checks,
        f"Unexpected check inventory: {len(checks)}"
    )

    print()
    print("Selection seed:", selection_seed)
    print("Submission seed:", submission_seed)
    print("Ordered evidence SHA256:", fingerprint(ordered))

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
print("=== STEP 143A.3F.6B FINAL SUMMARY ===")
print("Historical files verified: 159/159")
print("Preserved source and sidecar pairs: 23/23")
print("Pinned scientific sources: 5/5")
print("Exact preserved functions loaded: 10/10")
print("Comparison groups:", len(groups))
print("Compiled circuits:", len(entries))
print("Ordered circuit bindings:", len(ordered))
print("Integration checks:", f"{len(checks)}/{expected_checks}")
print("Adversarial binding rejections: 5/5")
print("Planned hardware measurements:", len(ordered) * shots)
print("Protected files unchanged: 205/205")
print("Historical archive unchanged: PASS")
print("Existing scientific source modifications: 0")
print("Files intentionally created: 0")
print("Hardware jobs submitted: 0")
print("COMPILED SUBMISSION INTEGRATION: PASS")
