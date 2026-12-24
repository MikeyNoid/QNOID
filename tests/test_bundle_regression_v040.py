import copy
import hashlib
import io
import contextlib
import runpy
import os
from pathlib import Path

def require(condition, message):
    if not condition:
        raise RuntimeError(message)

def digest(payload):
    return hashlib.sha256(payload).hexdigest()

print("=== STEP 143A.3F.12D.2 ===")

root = Path.cwd().resolve()

require(
    root == (Path.home() / "QNOID").resolve(),
    "Unexpected repository location"
)

pins = {
    "smartselect_v040_core.py":
        "cf1aadc5c15de369924a6521411b7b024a4c262d02f604ccdedcf9868097d62b",
    "smartselect_v040_plan.py":
        "d0afad8bd8432bd64fc5dd41f4f4b53d7cded91653997f381d7ea677cc66b7db",
    "smartselect_v040_storage.py":
        "bbe29b91a5710b709c1e8ab29380f6804a6fbac08519f18e37ea72156ddd6c9a",
    "tests/test_compiled_submission_original.py":
        "bb5feb1338c129a3461c0c9eef42abf931067de09bdb54ed553e80bf1b0bbffb",
    "tests/test_dual_fingerprint_original.py":
        "d60adbdf20983957ff8d8e8c4a0d655fa6ed7e427a07e454171e6539fc2f364a",
    "tests/test_plan_integration_original.py":
        "cd5d0cf763df99c04e7083def62db716d1e86293c8400b032b33222c6885bb94",
}

protected = {}

for name, expected in pins.items():

    path = root / name
    sidecar = path.with_suffix(".sha256")

    require(
        digest(path.read_bytes()) == expected,
        f"Source fingerprint mismatch: {name}"
    )

    require(
        sidecar.read_bytes() ==
        f"{expected}  {path.name}\n".encode("ascii"),
        f"Sidecar mismatch: {name}"
    )

    protected[path] = expected
    protected[sidecar] = digest(sidecar.read_bytes())

print("Permanent sources and sidecars: 12/12 MATCH")

import json

archive = root / "research" / "smartselect_v040_source_archive"

manifest_path = archive / "archive_manifest.json"

manifest_bytes = manifest_path.read_bytes()

manifest_hash = (
    "8a80e01e58b484acf21975fde438368d8"
    "cc7789a235a8b6c9a2924b56ef8988f"
)

require(
    digest(manifest_bytes) == manifest_hash,
    "Archive manifest mismatch"
)

protected[manifest_path] = manifest_hash

sidecar = archive / "archive_manifest.sha256"

require(
    sidecar.read_bytes() ==
    f"{manifest_hash}  archive_manifest.json\n".encode("ascii"),
    "Archive manifest sidecar mismatch"
)

protected[sidecar] = digest(sidecar.read_bytes())

for record in json.loads(manifest_bytes)["records"]:

    path = archive / record["filename"]
    sidecar = archive / record["sidecar"]

    payload = path.read_bytes()

    require(
        len(payload) == record["bytes"]
        and digest(payload) == record["sha256"],
        f"Archived command mismatch: {path.name}"
    )

    require(
        sidecar.read_bytes() ==
        f"{record['sha256']}  {path.name}\n".encode("ascii"),
        f"Archived sidecar mismatch: {path.name}"
    )

    protected[path] = record["sha256"]
    protected[sidecar] = digest(sidecar.read_bytes())

require(
    len(protected) == 46,
    "Protected inventory mismatch"
)

require(
    set(archive.iterdir()) ==
    {p for p in protected if p.parent == archive},
    "Archive inventory mismatch"
)

print("Scoped protected files: 46/46 MATCH")

destinations = (
    root / "smartselect_v040_bundle.py",
    root / "smartselect_v040_bundle.sha256",
)

bundle_pins = (
    "7f3752cf1bf9675f742d7a46a1d854a1177218e083bc07884d5c8da118c31873",
    "ff03c3d6cd9ff3085ca5820793d806face81a215a5ab740cc43b3f54a29a3796",
)

for path, expected in zip(destinations, bundle_pins):

    require(
        path.is_file()
        and not path.is_symlink()
        and not path.is_junction()
        and path.stat().st_nlink == 1,
        f"Unsafe permanent bundle dependency: {path}"
    )

    require(
        digest(path.read_bytes()) == expected,
        f"Permanent bundle dependency mismatch: {path}"
    )

    protected[path] = expected

require(
    len(protected) == 48,
    "Expanded protected inventory mismatch"
)

print("Permanent bundle dependencies: 2/2 MATCH")
print("Expanded protected inventory: 48/48 MATCH")

try:

    print("\n=== ORIGINAL COMPILED SUBMISSION REPLAY ===")

    output = io.StringIO()

    try:

        with contextlib.redirect_stdout(output):

            namespace = runpy.run_path(
                str(
                    root /
                    "tests/test_compiled_submission_original.py"
                ),
                run_name="__main__",
            )

    except BaseException:

        print(output.getvalue(), end="")
        raise

    lines = output.getvalue().splitlines()

    nonempty = [
        line.strip()
        for line in lines
        if line.strip()
    ]

    marker = "COMPILED SUBMISSION INTEGRATION: PASS"

    require(
        lines.count(marker) == 1
        and bool(nonempty)
        and nonempty[-1] == marker,
        "Historical completion marker mismatch"
    )

    print("Original compiled submission regression: PASS")

    ordered = namespace["ordered"]

    calibration_hash = namespace["calibration"]["sha256"]

    submission_hash = namespace["fingerprint"](ordered)

    require(
        calibration_hash ==
        "74fd2cbf15b5f3123e63d72a07dff03329a94b651a23036cb24e0c24ea07ccd4",
        "Calibration fingerprint mismatch"
    )

    require(
        submission_hash ==
        "b04418a32ac637caa653549ede4b63919adbd297f18dd8ef981d6bca31c54c52",
        "Submission fingerprint mismatch"
    )

    require(
        len(ordered) == 45,
        "Circuit inventory mismatch"
    )

    require(
        [r["submission_index"] for r, c in ordered]
        == list(range(45)),
        "Submission order mismatch"
    )

    trusted_records = copy.deepcopy(
        [record for record, circuit in ordered]
    )

    print("Historical calibration fingerprint: MATCH")
    print("Historical submission fingerprint: MATCH")
    print("Validated compiled circuits: 45/45")

    import smartselect_v040_plan as planner
    import smartselect_v040_storage as storage

    require(
        Path(planner.__file__).resolve() ==
        root / "smartselect_v040_plan.py",
        "Unexpected planning module location"
    )

    require(
        Path(storage.__file__).resolve() ==
        root / "smartselect_v040_storage.py",
        "Unexpected storage module location"
    )

    trusted_semantics = tuple(
        planner.semantic_fingerprint(circuit)
        for record, circuit in ordered
    )

    plan, artifacts = planner.build_plan(ordered)

    require(
        len(artifacts) == 45,
        "Planning artifact inventory mismatch"
    )

    require(
        plan["hardware_authorized"] is False
        and plan["execution_mode"] == "synthetic_prototype",
        "Unexpected hardware authorization"
    )

    trusted_binary_inventory = {
        filename: {
            "bytes": len(payload),
            "binary_sha256": digest(payload),
        }
        for filename, payload in artifacts.items()
    }

    plan_hash = digest(storage.canonical_json(plan))

    planner.validate_bound(
        plan,
        artifacts,
        plan_hash,
        trusted_records,
        trusted_semantics,
        calibration_hash,
        submission_hash,
        trusted_binary_inventory,
    )

    require(
        trusted_records ==
        [record for record, circuit in ordered],
        "Original submission records changed"
    )

    require(
        trusted_semantics == tuple(
            planner.semantic_fingerprint(circuit)
            for record, circuit in ordered
        ),
        "Original circuit semantics changed"
    )

    print("Permanent planning integration: PASS")
    print("Bound circuit artifacts: 45/45")
    print("Original circuit evidence unchanged: PASS")

    print("\n=== CURRENT SESSION FINGERPRINTS ===")
    print(f"Calibration SHA256: {calibration_hash}")
    print(f"Submission SHA256: {submission_hash}")
    print(f"Plan SHA256: {plan_hash}")
    print(f"Plan bytes: {len(storage.canonical_json(plan))}")
    print(f"Total QPY bytes: {sum(map(len, artifacts.values()))}")

    import tempfile
    import types
    from qiskit import qpy

    print("\n=== REUSABLE BUNDLE INTEGRATION ===")

    import smartselect_v040_bundle as module

    require(
        Path(module.__file__).resolve()
        == root / "smartselect_v040_bundle.py",
        "Permanent bundle import location mismatch"
    )

    require(
        digest(Path(module.__file__).read_bytes())
        == bundle_pins[0],
        "Permanent imported bundle fingerprint mismatch"
    )

    print("Permanent bundle import: PASS")

    require(
        module.planner is planner
        and module.storage is storage,
        "Permanent module binding mismatch"
    )

    print("Permanent module bindings: 2/2 PASS")

    original_plan = copy.deepcopy(plan)
    original_artifacts = dict(artifacts)
    original_records = copy.deepcopy(trusted_records)
    original_semantics = tuple(trusted_semantics)

    original_inventory = copy.deepcopy(
        trusted_binary_inventory
    )

    references = (
        trusted_records,
        trusted_semantics,
        calibration_hash,
        submission_hash,
        trusted_binary_inventory,
    )

    temp_parent = Path(
        tempfile.gettempdir()
    ).resolve()

    require(
        temp_parent != root
        and not temp_parent.is_relative_to(root),
        "Temporary workspace must be outside repository"
    )

    storage.checked_directory(temp_parent)

    original_load = qpy.load
    load_calls = []

    def counted_load(*args, **kwargs):

        load_calls.append(1)

        return original_load(*args, **kwargs)

    with tempfile.TemporaryDirectory(
        prefix="qnoid_bundle_roundtrip_",
        dir=str(temp_parent),
    ) as temporary:

        workspace = Path(temporary).resolve()

        bundle = workspace / "validation_bundle"

        require(
            not os.path.lexists(bundle),
            "Unexpected bundle destination"
        )

        qpy.load = counted_load

        try:

            print("\n=== MANIFEST PREPARATION ===")

            manifest = module.prepare_manifest(
                plan,
                artifacts,
                plan_hash,
                *references,
            )

            require(
                len(load_calls) == 0,
                "Manifest preparation deserialized QPY"
            )

            manifest_bytes = storage.canonical_json(
                manifest
            )

            manifest_hash = digest(manifest_bytes)

            require(
                storage.validate_manifest(
                    manifest,
                    manifest_hash,
                ) is True,
                "Prepared manifest validation failed"
            )

            print("Manifest preparation: PASS")
            print("Manifest preparation QPY loads: 0")

            print("\n=== REUSABLE BUNDLE WRITER ===")

            write_result = module.write_bundle(
                bundle,
                plan,
                artifacts,
                plan_hash,
                *references,
            )

            require(
                len(load_calls) == 45,
                "Unexpected writer QPY load count"
            )

            require(
                write_result["manifest_sha256"]
                == manifest_hash
                and write_result["manifest_bytes"]
                == len(manifest_bytes)
                and write_result["plan_sha256"]
                == plan_hash
                and write_result["artifact_count"] == 45
                and write_result["hardware_authorized"]
                is False,
                "Writer result mismatch"
            )

            print("Reusable bundle writer: PASS")
            print("Writer circuit restorations: 45/45")

            print("\n=== INDEPENDENT BUNDLE VERIFICATION ===")

            load_calls.clear()

            verified = module.verify_bundle(
                bundle,
                len(manifest_bytes),
                manifest_hash,
                plan_hash,
                *references,
            )

            require(
                len(load_calls) == 45,
                "Unexpected verifier QPY load count"
            )

            require(
                verified["plan"] == original_plan,
                "Restored plan mismatch"
            )

            require(
                verified["manifest"] == manifest,
                "Restored manifest mismatch"
            )

            require(
                verified["artifacts"] == original_artifacts,
                "Restored artifact bytes mismatch"
            )

            require(
                len(verified["circuits"]) == 45,
                "Restored circuit inventory mismatch"
            )

            for index, circuit in enumerate(
                verified["circuits"]
            ):

                require(
                    planner.semantic_fingerprint(circuit)
                    == trusted_semantics[index],
                    f"Restored semantic mismatch: {index}"
                )

            print("Independent bundle verification: PASS")
            print("Exact binary artifacts: 45/45")
            print("Semantic fingerprints: 45/45")
            print("Verifier circuit restorations: 45/45")

            def snapshot():

                return {
                    path.relative_to(bundle).as_posix():
                        (
                            "file",
                            len(path.read_bytes()),
                            digest(path.read_bytes()),
                        )
                        if path.is_file()
                        else ("directory",)
                    for path in bundle.rglob("*")
                }

            original_snapshot = snapshot()

            print("\n=== INITIAL NEGATIVE CONTROLS ===")

            load_calls.clear()

            wrong_hash = (
                "0" if manifest_hash[0] != "0" else "1"
            ) + manifest_hash[1:]

            def reject(function, description):

                try:

                    function()

                except (
                    RuntimeError,
                    ValueError,
                    OSError,
                ) as error:

                    print(
                        f"REJECTED: {description}: {error}"
                    )

                else:

                    raise RuntimeError(
                        f"Invalid input accepted: {description}"
                    )

                require(
                    len(load_calls) == 0,
                    "Negative control deserialized QPY"
                )

                require(
                    snapshot() == original_snapshot,
                    "Negative control changed bundle"
                )

            reject(
                lambda: module.verify_bundle(
                    bundle,
                    len(manifest_bytes),
                    wrong_hash,
                    plan_hash,
                    *references,
                ),
                "Incorrect trusted manifest fingerprint",
            )

            reject(
                lambda: module.write_bundle(
                    bundle,
                    plan,
                    artifacts,
                    plan_hash,
                    *references,
                ),
                "Existing bundle destination",
            )

            print("Initial negative controls: 2/2")
            print("Negative control QPY loads: 0")
            print("Negative control bundle integrity: PASS")

            print("\n=== COMPREHENSIVE ADVERSARIAL REGRESSION ===")

            adversarial_checks = []

            def verify_current():

                return module.verify_bundle(
                    bundle,
                    len(manifest_bytes),
                    manifest_hash,
                    plan_hash,
                    *references,
                )

            def forbidden_load(*args, **kwargs):

                load_calls.append(1)

                raise AssertionError(
                    "Invalid bundle reached QPY deserialization"
                )

            def reject_disk(description, mutate, restore):

                load_calls.clear()

                try:

                    mutate()

                    try:

                        verify_current()

                    except (
                        RuntimeError,
                        ValueError,
                        OSError,
                        UnicodeError,
                    ) as error:

                        print(
                            f"REJECTED: {description}: {error}"
                        )

                    else:

                        raise RuntimeError(
                            f"Invalid bundle accepted: {description}"
                        )

                    require(
                        len(load_calls) == 0,
                        f"Invalid QPY load: {description}"
                    )

                finally:

                    restore()

                require(
                    snapshot() == original_snapshot,
                    f"Bundle restoration mismatch: {description}"
                )

                adversarial_checks.append(description)

            def reject_missing(path):

                payload = path.read_bytes()

                reject_disk(
                    f"Missing {path.relative_to(bundle)}",
                    lambda: path.unlink(),
                    lambda: path.write_bytes(payload),
                )

            def reject_replacement(path, replacement, label):

                payload = path.read_bytes()

                reject_disk(
                    f"{label}: {path.relative_to(bundle)}",
                    lambda: path.write_bytes(replacement),
                    lambda: path.write_bytes(payload),
                )

            def flipped(payload):

                require(bool(payload), "Empty corruption target")

                index = len(payload) // 2

                return (
                    payload[:index]
                    + bytes([payload[index] ^ 1])
                    + payload[index + 1:]
                )

            controls = sorted(
                bundle / name
                for name in module.ROOT_NAMES
                if name != "artifacts"
            )

            require(
                len(controls) == 5,
                "Unexpected control inventory"
            )

            artifact_dir = bundle / "artifacts"

            selected_artifacts = [
                artifact_dir / f"circuit_{index:03d}.qpy"
                for index in (0, 22, 44)
            ]

            qpy.load = forbidden_load

            try:

                print("\n--- Missing files ---")

                for path in controls:

                    reject_missing(path)

                for path in selected_artifacts:

                    reject_missing(path)

                print("\n--- Corrupted control files ---")

                for path in controls:

                    reject_replacement(
                        path,
                        flipped(path.read_bytes()),
                        "Same-size corruption",
                    )

                print("\n--- Corrupted quantum artifacts ---")

                for path in selected_artifacts:

                    payload = path.read_bytes()

                    for label, replacement in (
                        ("Same-size corruption", flipped(payload)),
                        ("Truncated artifact", payload[:-1]),
                        ("Extended artifact", payload + b"\x00"),
                    ):

                        reject_replacement(
                            path,
                            replacement,
                            label,
                        )

                print("\n--- Unexpected inventory ---")

                for parent in (bundle, artifact_dir):

                    extra = parent / "unexpected_test_file.bin"

                    require(
                        not os.path.lexists(extra),
                        "Unexpected test destination"
                    )

                    reject_disk(
                        f"Extra file in {parent.name}",
                        lambda: extra.write_bytes(b"unexpected"),
                        lambda: extra.unlink(),
                    )

                extra_directory = artifact_dir / "unexpected_directory"

                require(
                    not os.path.lexists(extra_directory),
                    "Unexpected test directory"
                )

                reject_disk(
                    "Extra artifact directory",
                    lambda: extra_directory.mkdir(),
                    lambda: extra_directory.rmdir(),
                )

                print("\n--- Directory substitutions ---")

                substitution_targets = controls + [
                    selected_artifacts[0],
                    selected_artifacts[-1],
                ]

                for path in substitution_targets:

                    payload = path.read_bytes()

                    def substitute_directory():

                        path.unlink()
                        path.mkdir()

                    def restore_directory():

                        if path.is_dir():

                            path.rmdir()

                        path.write_bytes(payload)

                    reject_disk(
                        f"Directory substitution: {path.name}",
                        substitute_directory,
                        restore_directory,
                    )

                print("\n--- Hard-link substitutions ---")

                for index, path in enumerate(
                    substitution_targets
                ):

                    payload = path.read_bytes()

                    external = workspace / f"hardlink_{index}.bin"

                    require(
                        not os.path.lexists(external),
                        "Unexpected hard-link test destination"
                    )

                    external.write_bytes(payload)

                    def substitute_link():

                        path.unlink()
                        os.link(external, path)

                        require(
                            path.stat().st_nlink == 2,
                            "Hard-link test setup failed"
                        )

                    def restore_link():

                        if os.path.lexists(path):

                            path.unlink()

                        path.write_bytes(payload)

                        external.unlink()

                    reject_disk(
                        f"Hard-link substitution: {path.name}",
                        substitute_link,
                        restore_link,
                    )

                print("\n--- Coordinated evidence substitution ---")

                artifact_path = selected_artifacts[0]

                manifest_path = bundle / "trusted_manifest.json"

                manifest_sidecar = (
                    bundle / "trusted_manifest.sha256"
                )

                completion_path = bundle / "COMPLETE.json"

                coordinated_paths = (
                    artifact_path,
                    manifest_path,
                    manifest_sidecar,
                    completion_path,
                )

                coordinated_originals = {
                    path: path.read_bytes()
                    for path in coordinated_paths
                }

                altered_artifact = flipped(
                    coordinated_originals[artifact_path]
                )

                altered_manifest = copy.deepcopy(manifest)

                matching_records = [
                    record
                    for record in altered_manifest["artifacts"]
                    if record["filename"] == artifact_path.name
                ]

                require(
                    len(matching_records) == 1,
                    "Coordinated mutation record mismatch"
                )

                matching_records[0]["binary_sha256"] = digest(
                    altered_artifact
                )

                altered_manifest_bytes = storage.canonical_json(
                    altered_manifest
                )

                altered_manifest_hash = digest(
                    altered_manifest_bytes
                )

                require(
                    altered_manifest_hash != manifest_hash,
                    "Coordinated mutation did not change fingerprint"
                )

                def coordinated_mutation():

                    artifact_path.write_bytes(
                        altered_artifact
                    )

                    manifest_path.write_bytes(
                        altered_manifest_bytes
                    )

                    manifest_sidecar.write_bytes(
                        module.sidecar_bytes(
                            altered_manifest_hash,
                            "trusted_manifest.json",
                        )
                    )

                    completion_path.write_bytes(
                        module.completion_bytes(
                            altered_manifest_hash
                        )
                    )

                def coordinated_restore():

                    for path, payload in (
                        coordinated_originals.items()
                    ):

                        path.write_bytes(payload)

                reject_disk(
                    "Coordinated artifact and manifest replacement",
                    coordinated_mutation,
                    coordinated_restore,
                )

                print("\n--- Independent trusted references ---")

                def reject_reference(description, arguments):

                    load_calls.clear()

                    try:

                        module.verify_bundle(
                            bundle,
                            *arguments,
                        )

                    except (
                        RuntimeError,
                        ValueError,
                        OSError,
                        UnicodeError,
                    ) as error:

                        print(
                            f"REJECTED: {description}: {error}"
                        )

                    else:

                        raise RuntimeError(
                            f"Invalid reference accepted: {description}"
                        )

                    require(
                        len(load_calls) == 0,
                        "Invalid trusted reference reached QPY"
                    )

                    require(
                        snapshot() == original_snapshot,
                        "Trusted reference test changed bundle"
                    )

                    adversarial_checks.append(description)

                wrong_plan_hash = digest(
                    b"incorrect trusted plan"
                )

                reject_reference(
                    "Incorrect trusted plan fingerprint",
                    (
                        len(manifest_bytes),
                        manifest_hash,
                        wrong_plan_hash,
                        *references,
                    ),
                )

                reject_reference(
                    "Incorrect trusted manifest size",
                    (
                        len(manifest_bytes) + 1,
                        manifest_hash,
                        plan_hash,
                        *references,
                    ),
                )

                altered_inventory = copy.deepcopy(
                    trusted_binary_inventory
                )

                altered_inventory[
                    artifact_path.name
                ]["binary_sha256"] = digest(
                    altered_artifact
                )

                reject_reference(
                    "Incorrect trusted binary fingerprint",
                    (
                        len(manifest_bytes),
                        manifest_hash,
                        plan_hash,
                        trusted_records,
                        trusted_semantics,
                        calibration_hash,
                        submission_hash,
                        altered_inventory,
                    ),
                )

                altered_semantics = list(trusted_semantics)

                altered_semantics[0] = digest(
                    b"incorrect circuit semantics"
                )

                reject_reference(
                    "Incorrect trusted semantic fingerprint",
                    (
                        len(manifest_bytes),
                        manifest_hash,
                        plan_hash,
                        trusted_records,
                        altered_semantics,
                        calibration_hash,
                        submission_hash,
                        trusted_binary_inventory,
                    ),
                )

                print("\n--- Strict JSON rejection tests ---")

                json_cases = (
                    ("Duplicate key", b'{"a":1,"a":2}'),
                    ("Nested duplicate", b'{"a":{"b":1,"b":2}}'),
                    ("NaN", b'{"a":NaN}'),
                    ("Positive infinity", b'{"a":Infinity}'),
                    ("Negative infinity", b'{"a":-Infinity}'),
                    ("Numeric overflow", b'{"a":1e999}'),
                    ("Invalid UTF-8", b'{"a":"\xff"}'),
                    ("Trailing data", b'{"a":1}x'),
                    ("Noncanonical whitespace", b'{"a": 1}'),
                    ("Noncanonical key order", b'{"b":2,"a":1}'),
                    ("Empty payload", b""),
                    ("Mutable payload", bytearray(b'{"a":1}')),
                )

                json_rejections = []

                for description, payload in json_cases:

                    try:

                        module.strict_json(payload)

                    except (
                        RuntimeError,
                        ValueError,
                        TypeError,
                        UnicodeError,
                    ) as error:

                        print(
                            f"REJECTED JSON: {description}: {error}"
                        )

                    else:

                        raise RuntimeError(
                            f"Invalid JSON accepted: {description}"
                        )

                    json_rejections.append(description)

                require(
                    len(json_rejections) == 12,
                    "JSON rejection inventory mismatch"
                )

                require(
                    len(adversarial_checks) == 44,
                    (
                        "Adversarial inventory mismatch: "
                        f"{len(adversarial_checks)}"
                    )
                )

                require(
                    snapshot() == original_snapshot,
                    "Final adversarial restoration mismatch"
                )

                require(
                    len(load_calls) == 0,
                    "Invalid bundle reached QPY deserialization"
                )

            finally:

                qpy.load = counted_load

            print("\n--- Final positive restoration ---")

            load_calls.clear()

            restored = verify_current()

            require(
                len(load_calls) == 45
                and len(restored["circuits"]) == 45
                and restored["plan"] == original_plan
                and restored["artifacts"] == original_artifacts
                and restored["manifest"] == manifest,
                "Final positive restoration failed"
            )

            require(
                snapshot() == original_snapshot,
                "Final positive verification changed bundle"
            )

            print("\n=== ADVERSARIAL REGRESSION SUMMARY ===")
            print("Disk and trusted reference rejections: 44/44")
            print("Strict JSON rejections: 12/12")
            print("New adversarial checks: 56/56")
            print("Invalid QPY deserializations: 0")
            print("Final positive circuit restorations: 45/45")
            print("Original bundle snapshot restored: PASS")

            print("COMPREHENSIVE ADVERSARIAL REGRESSION: PASS")

            print("\n=== INTERRUPTED-WRITE SAFEGUARDS ===")

            require(
                "COMPLETE.json" in module.ROOT_NAMES,
                "Completion filename inventory mismatch"
            )

            completion_name = "COMPLETE.json"

            require(
                len(module.ROOT_NAMES) == 6
                and len(module.ARTIFACT_NAMES) == 45,
                "Unexpected bundle inventory"
            )

            original_write = storage.write_exclusive

            class SimulatedInterruption(RuntimeError):
                pass

            interrupted_checks = []
            premature_checks = []

            def forbidden_load(*args, **kwargs):

                load_calls.append(1)

                raise AssertionError(
                    "Incomplete bundle reached QPY deserialization"
                )

            def reject_incomplete(directory, description):

                load_calls.clear()

                qpy.load = forbidden_load

                try:

                    try:

                        module.verify_bundle(
                            directory,
                            len(manifest_bytes),
                            manifest_hash,
                            plan_hash,
                            *references,
                        )

                    except (
                        RuntimeError,
                        ValueError,
                        OSError,
                    ) as error:

                        print(
                            f"REJECTED: {description}: {error}"
                        )

                    else:

                        raise RuntimeError(
                            f"Incomplete bundle accepted: {description}"
                        )

                    require(
                        len(load_calls) == 0,
                        "Incomplete bundle deserialized QPY"
                    )

                finally:

                    qpy.load = counted_load

            for stop_after in (0, 1, 4, 5, 26, 49):

                target = workspace / f"interrupted_{stop_after:02d}"

                require(
                    not os.path.lexists(target),
                    "Interrupted-write destination already exists"
                )

                successful_writes = []

                def interrupted_write(*args, **kwargs):

                    if len(successful_writes) == stop_after:

                        raise SimulatedInterruption(
                            f"Interrupted after {stop_after} writes"
                        )

                    result = original_write(*args, **kwargs)

                    successful_writes.append(1)

                    return result

                storage.write_exclusive = interrupted_write

                load_calls.clear()

                try:

                    try:

                        module.write_bundle(
                            target,
                            plan,
                            artifacts,
                            plan_hash,
                            *references,
                        )

                    except SimulatedInterruption:

                        require(
                            len(successful_writes) == stop_after,
                            "Interruption stage mismatch"
                        )

                    else:

                        raise RuntimeError(
                            "Simulated interruption did not occur"
                        )

                    require(
                        len(load_calls) == 45,
                        "Unexpected pre-write validation count"
                    )

                finally:

                    storage.write_exclusive = original_write

                require(
                    target.is_dir(),
                    "Interrupted bundle directory missing"
                )

                require(
                    not os.path.lexists(target / completion_name),
                    "Interrupted bundle contains completion marker"
                )

                actual_files = sum(
                    path.is_file()
                    for path in target.rglob("*")
                )

                require(
                    actual_files == stop_after,
                    "Interrupted bundle file count mismatch"
                )

                reject_incomplete(
                    target,
                    f"Interrupted after {stop_after} writes",
                )

                interrupted_checks.append(stop_after)

                require(
                    snapshot() == original_snapshot,
                    "Interrupted-write test changed valid bundle"
                )

            print("Interrupted-write stages: 6/6 PASS")

            print("\n=== PREMATURE COMPLETION SAFEGUARDS ===")

            import shutil

            for index in (0, 22, 44):

                target = workspace / f"premature_{index:03d}"

                require(
                    not os.path.lexists(target),
                    "Premature completion destination exists"
                )

                shutil.copytree(bundle, target)

                missing = (
                    target / "artifacts"
                    / f"circuit_{index:03d}.qpy"
                )

                require(
                    missing.is_file(),
                    "Premature completion test artifact missing"
                )

                missing.unlink()

                require(
                    (target / completion_name).read_bytes()
                    == (bundle / completion_name).read_bytes(),
                    "Premature completion marker mismatch"
                )

                reject_incomplete(
                    target,
                    f"Completion marker with missing circuit {index}",
                )

                premature_checks.append(index)

                require(
                    snapshot() == original_snapshot,
                    "Premature completion test changed valid bundle"
                )

            require(
                interrupted_checks == [0, 1, 4, 5, 26, 49]
                and premature_checks == [0, 22, 44],
                "Filesystem test inventory mismatch"
            )

            require(
                storage.write_exclusive is original_write,
                "Original storage writer not restored"
            )

            print("Premature completion cases: 3/3 PASS")

            load_calls.clear()

            restored = module.verify_bundle(
                bundle,
                len(manifest_bytes),
                manifest_hash,
                plan_hash,
                *references,
            )

            require(
                len(load_calls) == 45
                and len(restored["circuits"]) == 45
                and restored["plan"] == original_plan
                and restored["artifacts"] == original_artifacts
                and restored["manifest"] == manifest,
                "Final positive bundle restoration failed"
            )

            require(
                snapshot() == original_snapshot,
                "Final bundle snapshot mismatch"
            )

            print("\n=== INTERRUPTED-WRITE REGRESSION SUMMARY ===")
            print("Interrupted-write stages: 6/6")
            print("Premature completion cases: 3/3")
            print("Incomplete bundle rejection tests: 9/9")
            print("Invalid bundle QPY deserializations: 0")
            print("Final positive circuit restorations: 45/45")
            print("Original storage writer restored: PASS")
            print("Original bundle snapshot unchanged: PASS")

            filesystem_regression_passed = True

            print("INTERRUPTED-WRITE SAFEGUARDS: PASS")

        finally:

            qpy.load = original_load

        require(
            plan == original_plan
            and artifacts == original_artifacts
            and trusted_records == original_records
            and trusted_semantics == original_semantics
            and trusted_binary_inventory
            == original_inventory,
            "Original in-memory evidence changed"
        )

        require(
            {path.name for path in bundle.iterdir()}
            == module.ROOT_NAMES,
            "Bundle root inventory mismatch"
        )

        require(
            {
                path.name
                for path in (bundle / "artifacts").iterdir()
            }
            == module.ARTIFACT_NAMES,
            "Bundle artifact inventory mismatch"
        )

        file_count = sum(
            path.is_file()
            for path in bundle.rglob("*")
        )

        require(
            file_count == 50,
            "Final bundle file count mismatch"
        )

        print("\n=== VERIFIED BUNDLE FINGERPRINTS ===")
        print(f"Plan SHA256: {plan_hash}")
        print(f"Manifest SHA256: {manifest_hash}")
        print(f"Manifest bytes: {len(manifest_bytes)}")
        print(
            "Total QPY bytes: "
            f"{sum(map(len, artifacts.values()))}"
        )

        print("Final bundle files: 50/50")
        print("Original in-memory evidence unchanged: PASS")

    require(
        not os.path.lexists(workspace),
        "Temporary workspace cleanup failed"
    )

    require(
        Path.cwd().resolve() == root,
        "Repository working directory mismatch"
    )

    print("Temporary workspace cleanup: PASS")

    bundle_roundtrip_passed = True

finally:

    for path, expected in protected.items():

        require(
            digest(path.read_bytes()) == expected,
            f"Protected file changed: {path}"
        )

    require(
        all(
            path.is_file()
            and not path.is_symlink()
            and not path.is_junction()
            and path.stat().st_nlink == 1
            and digest(path.read_bytes()) == expected
            for path, expected in zip(
                destinations,
                bundle_pins,
            )
        ),
        "Permanent bundle dependency changed"
    )

    print("\nScoped protected files unchanged: 48/48")
    print("Permanent bundle dependencies unchanged: 2/2")

print("\n=== STEP 143A.3F.12D.2 FINAL SUMMARY ===")
print("Original compiled submission regression: PASS")
print("Historical location safeguard: SATISFIED")
print("Historical destination safeguards adapted: 2")
print("Calibration fingerprint: MATCH")
print("Submission fingerprint: MATCH")
print("Validated compiled circuits: 45/45")
print("Permanent planning integration: PASS")
print("Bound circuit artifacts: 45/45")
print("Original circuit evidence unchanged: PASS")
print("Scoped protected files unchanged: 48/48")
print("Permanent files intentionally created: 0")
print("Hardware jobs submitted: 0")

print("\nDIRECT SYNTHETIC CIRCUIT INTEGRATION: PASS")

require(
    bundle_roundtrip_passed is True
    and filesystem_regression_passed is True,
    "Required regression completion flag missing"
)

require(
    len(adversarial_checks) == 44
    and len(json_rejections) == 12
    and len(interrupted_checks) == 6
    and len(premature_checks) == 3,
    "Final regression inventory mismatch"
)

print("\n=== PERMANENT BUNDLE REGRESSION SUMMARY ===")
print("Permanent bundle import: PASS")
print("Initial negative controls: 2/2")
print("Adversarial rejection tests: 56/56")
print("Interrupted-write stages: 6/6")
print("Premature completion cases: 3/3")
print("Total rejection tests: 67/67")
print("Invalid bundle QPY deserializations: 0")
print("Final positive circuit restorations: 45/45")
print("Scoped protected files unchanged: 48/48")
print("Permanent files intentionally created: 0")
print("Hardware jobs submitted: 0")

print("\nPERMANENT BUNDLE REGRESSION: PASS")
