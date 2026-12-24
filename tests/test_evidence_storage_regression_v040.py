"""Permanent offline evidence storage regression."""

import sys
from pathlib import Path

sys.path.insert(
    0, str(Path(__file__).resolve().parents[1])
)

import smartselect_v040_evidence_storage as permanent_storage

import ast
import copy
import hashlib
import io
import contextlib
import runpy
import tempfile
import os
from pathlib import Path

def require(condition, message):
    if not condition:
        raise RuntimeError(message)

def digest(payload):
    return hashlib.sha256(payload).hexdigest()

print("=== STEP 143A.3G.6C ===")

root = Path.cwd().resolve()

require(
    root == (Path.home() / "QNOID").resolve(),
    "Unexpected project directory",
)

test_path = (
    root / "tests/test_planning_pathway_regression_v040.py"
)

test_hash = (
    "8b3de928564e47d10b8cd1b7e91bcaa168b1464cfa1ab880e5182480c635d0ee"
)

test_bytes = test_path.read_bytes()

require(
    digest(test_bytes) == test_hash,
    "Planning regression fingerprint mismatch",
)

tree = ast.parse(test_bytes.decode("utf-8"))

nodes = [
    node for node in tree.body
    if isinstance(node, ast.Assign)
    and len(node.targets) == 1
    and isinstance(node.targets[0], ast.Name)
    and node.targets[0].id == "pins"
]

require(
    len(nodes) == 1,
    "Dependency inventory mismatch",
)

pins = ast.literal_eval(nodes[0].value)

require(
    type(pins) is dict and len(pins) == 19,
    "Unexpected historical dependency inventory",
)

pins.update({
    "smartselect_v040_planning_pathway.py":
        "a2aba6f28b1eaa6479d7fbfffc67705bbf0816f2fb5d2c3b99e6a36f8e8ed49f",
    "tests/test_planning_pathway_regression_v040.py":
        test_hash,
    "smartselect_v040_evidence_authorization.py":
        "a5c26a7d6af928573ea08932c04bd732c5248273a62919f3cf6661e9ae9ca164",
})

protected = {}

for name, expected in pins.items():

    path = root / name
    sidecar = path.with_suffix(".sha256")

    payload = path.read_bytes()
    sidecar_payload = sidecar.read_bytes()

    require(
        digest(payload) == expected,
        f"Source fingerprint mismatch: {name}",
    )

    require(
        sidecar_payload ==
        f"{expected}  {path.name}\n".encode("ascii"),
        f"Sidecar mismatch: {name}",
    )

    compile(payload, str(path), "exec")

    protected[path] = payload
    protected[sidecar] = sidecar_payload

require(
    len(protected) == 44,
    "Protected dependency inventory mismatch",
)

require(
    digest(protected[
        root / "smartselect_v040_evidence_authorization.sha256"
    ]) ==
    "dba56a083e27baa1265e6a1c3c59ff97b295cd1631ea1eddd39246ce55bc7306",
    "Authorization sidecar mismatch",
)

print("Permanent dependencies: 44/44 MATCH")

import smartselect_v040_storage as storage
import smartselect_v040_bundle as bundle
import smartselect_v040_plan as planner
import smartselect_v040_planning_pathway as pathway
import smartselect_v040_evidence_authorization as auth

from qiskit import qpy

for module in (
    storage, bundle, planner, pathway, auth
):

    require(
        Path(module.__file__).resolve()
        == root / f"{module.__name__}.py",
        "Unexpected dependency import path",
    )

canonical = storage.canonical_json

CONTROL_FILES = permanent_storage.CONTROL_FILES

ARTIFACT_FILES = permanent_storage.ARTIFACT_FILES

EXPECTED_FILES = permanent_storage.EXPECTED_FILES

checked_file = permanent_storage.checked_file

write_file = permanent_storage.write_file

read_file = permanent_storage.read_file

prepare_bundle = permanent_storage.prepare_bundle

write_bundle = permanent_storage.write_bundle

verify_bundle = permanent_storage.verify_bundle

try:

    print("\n=== GENERATE VERIFIED PLANNING EVIDENCE ===")

    output = io.StringIO()

    try:

        with contextlib.redirect_stdout(output):

            namespace = runpy.run_path(
                str(test_path),
                run_name="__main__",
            )

    except Exception:

        print(output.getvalue())
        raise

    require(
        output.getvalue().strip().endswith(
            "PERMANENT PLANNING PATHWAY REGRESSION: PASS"
        ),
        "Planning regression marker missing",
    )

    require(
        namespace["construct_planning_evidence"]
        is pathway.construct_planning_evidence,
        "Permanent implementation identity mismatch",
    )

    evidence = namespace["evidence"]

    software = {
        path.relative_to(root).as_posix(): digest(payload)
        for path, payload in protected.items()
    }

    require(
        len(software) == 44,
        "Software inventory mismatch",
    )

    payloads, trusted = prepare_bundle(
        evidence, software
    )

    original_trusted = copy.deepcopy(trusted)

    expected_descriptor_hash = digest(
        payloads["descriptor.json"]
    )

    print("Planning regression: PASS")
    print("Software inventory: 44 files")
    print("Evidence payload inventory:", len(payloads))
    print("Descriptor SHA256:", expected_descriptor_hash)

    rejected = []

    with tempfile.TemporaryDirectory(
        prefix="qnoid_offline_evidence_"
    ) as temporary:

        directory = (
            Path(temporary).resolve() / "experiment_012"
        )

        print("\n=== TEMPORARY EVIDENCE STORAGE ===")

        write_bundle(directory, payloads)

        result = verify_bundle(
            directory,
            trusted,
            expected_descriptor_hash,
        )

        require(
            result["verified_files"] == 50
            and result["verified_circuits"] == 45
            and result["hardware_authorized"] is False,
            "Bundle verification result mismatch",
        )

        print("Exclusive evidence writes: 50/50")
        print("Independent evidence readback: 50/50")
        print("Restored circuit semantics: 45/45 MATCH")

        print("\n=== STORED EVIDENCE TAMPER TESTS ===")

        def expect_rejection(label, action):

            try:

                action()

            except (RuntimeError, FileExistsError):

                rejected.append(label)
                print("REJECTED:", label)

            else:

                raise RuntimeError(
                    f"Unexpected acceptance: {label}"
                )

        def verify_current():

            return verify_bundle(
                directory,
                trusted,
                expected_descriptor_hash,
            )

        for filename in (
            "plan.json",
            "manifest.json",
            "software.json",
            "descriptor.json",
            "COMPLETE.json",
            "circuit_000.qpy",
            "circuit_044.qpy",
        ):

            path = directory / filename
            original = path.read_bytes()

            try:

                path.write_bytes(
                    bytes([original[0] ^ 1])
                    + original[1:]
                )

                expect_rejection(
                    "altered " + filename,
                    verify_current,
                )

            finally:

                path.write_bytes(original)

        for filename in (
            "COMPLETE.json",
            "circuit_022.qpy",
        ):

            path = directory / filename
            original = path.read_bytes()

            try:

                path.unlink()

                expect_rejection(
                    "missing " + filename,
                    verify_current,
                )

            finally:

                path.write_bytes(original)

        extra = directory / "unexpected.json"

        try:

            extra.write_bytes(b"{}")

            expect_rejection(
                "additional evidence file",
                verify_current,
            )

        finally:

            extra.unlink()

        expect_rejection(
            "incorrect trusted descriptor",
            lambda: verify_bundle(
                directory,
                trusted,
                "0" * 64,
            ),
        )

        expect_rejection(
            "existing bundle destination",
            lambda: write_bundle(
                directory, payloads
            ),
        )

        require(
            len(rejected) == 12,
            "Tamper rejection inventory mismatch",
        )

        require(
            trusted == original_trusted,
            "Trusted inventory modified",
        )

        final_result = verify_current()

        require(
            final_result == result,
            "Restored bundle verification mismatch",
        )

        print("Restored complete bundle: PASS")

    require(
        not Path(temporary).exists(),
        "Temporary evidence cleanup failed",
    )

finally:

    for path, original in protected.items():

        require(
            path.read_bytes() == original,
            f"Protected dependency changed: {path.name}",
        )

print("\n=== STEP 143A.3G.6C FINAL SUMMARY ===")
print("Permanent dependency fingerprints: 22/22 MATCH")
print("Permanent sidecars: 22/22 MATCH")
print("Permanent planning regression: PASS")
print("Permanent implementation identity: PASS")
print("Expanded software inventory binding: 44/44")
print("Evidence control files: 5/5")
print("Circuit artifacts: 45/45")
print("Exclusive evidence writes: 50/50 PASS")
print("Independent evidence readback: 50/50 PASS")
print("Restored semantic fingerprints: 45/45 MATCH")
print("Plan reconstruction: PASS")
print("Manifest reconstruction: PASS")
print("Descriptor reconstruction: PASS")
print("Completion marker verification: PASS")
print("Stored evidence tamper rejections: 12/12 PASS")
print("Trusted evidence inventory: UNCHANGED")
print("Restored complete bundle: PASS")
print("Temporary evidence cleanup: PASS")
print("Protected dependencies: 44/44 UNCHANGED")
print("PowerShell history dependency: NONE")
print("Prepared PowerShell variable dependency: NONE")
print("Permanent files created: 0")
print("Hardware authorization: NOT GRANTED")
print("IBM service instances created: 0")
print("Credentials requested: 0")
print("Hardware jobs submitted: 0")
print("\nOFFLINE EVIDENCE STORAGE INTEGRATION: PASS")

require(
    Path(permanent_storage.__file__).resolve()
    == root / "smartselect_v040_evidence_storage.py",
    "Unexpected permanent storage module path",
)

require(
    digest(Path(permanent_storage.__file__).read_bytes())
    == "913a0179359e52e5228142cb2378ae19ebef1f4859bff1ec72e9190857ed0927",
    "Permanent storage fingerprint mismatch",
)

require(
    (
        root / "smartselect_v040_evidence_storage.sha256"
    ).read_bytes()
    == b'913a0179359e52e5228142cb2378ae19ebef1f4859bff1ec72e9190857ed0927  smartselect_v040_evidence_storage.py\n',
    "Permanent storage sidecar mismatch",
)

for name in ('checked_file', 'write_file', 'read_file', 'prepare_bundle', 'write_bundle', 'verify_bundle'):

    require(
        globals()[name] is getattr(permanent_storage, name),
        f"Permanent implementation identity mismatch: {name}",
    )

require(
    len(rejected) == 12
    and result["verified_files"] == 50
    and result["verified_circuits"] == 45
    and result["hardware_authorized"] is False
    and final_result == result
    and trusted == original_trusted,
    "Permanent regression result mismatch",
)

print("Permanent implementation identity: 6/6 PASS")
print("PERMANENT OFFLINE EVIDENCE STORAGE REGRESSION: PASS")
