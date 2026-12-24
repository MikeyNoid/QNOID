# QNOID SmartSelect v0.4.0 execution storage regression
# Derived from the fingerprint-verified storage prototype.
# Run from the QNOID project root.
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import smartselect_v040_execution_storage as extracted_storage

import hashlib
import os
import re
import tempfile
from pathlib import Path

def require(condition, message):
    if not condition:
        raise RuntimeError(message)

def digest(payload):
    return hashlib.sha256(payload).hexdigest()

print("=== STEP 143A.3G.2B ===")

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
    "smartselect_v040_bundle.py":
        "7f3752cf1bf9675f742d7a46a1d854a1177218e083bc07884d5c8da118c31873",
    "tests/test_bundle_regression_v040.py":
        "30b6ce1b5ab68ae4893f843d5faf1374e427e6396bfd371d14f4885c5379532e",
}

protected = {}

for name, expected in pins.items():

    require(
        re.fullmatch(r"[0-9a-f]{64}", expected)
        is not None,
        f"Invalid fingerprint length: {name}"
    )

    path = root / name
    sidecar = path.with_suffix(".sha256")

    for item in (path, sidecar):

        require(
            item.is_file()
            and not item.is_symlink()
            and not item.is_junction()
            and item.stat().st_nlink == 1,
            f"Unsafe dependency: {item}"
        )

    require(
        digest(path.read_bytes()) == expected,
        f"Dependency mismatch: {name}"
    )

    require(
        sidecar.read_bytes() ==
        f"{expected}  {path.name}\n".encode("ascii"),
        f"Sidecar mismatch: {name}"
    )

    protected[path] = expected
    protected[sidecar] = digest(sidecar.read_bytes())

print("Permanent dependencies: 10/10 MATCH")

import smartselect_v040_storage as storage
import smartselect_v040_bundle as bundle

for module in (storage, bundle):

    require(
        Path(module.__file__).resolve()
        == root / (module.__name__ + ".py"),
        "Unexpected module location"
    )

original_functions = {
    name: getattr(storage, name)
    for name in (
        "valid_filename",
        "checked_directory",
        "checked_path",
        "write_exclusive",
        "read_verified",
    )
}

EXECUTION_FILES = extracted_storage.EXECUTION_FILES

MAX_RECORD_BYTES = extracted_storage.MAX_RECORD_BYTES

require(
    MAX_RECORD_BYTES == storage.MAX_FILE_BYTES,
    "Unexpected storage size limit"
)

execution_filename = extracted_storage.execution_filename

execution_path = extracted_storage.execution_path

execution_write = extracted_storage.execution_write

execution_read = extracted_storage.execution_read

execution_read_verified = extracted_storage.execution_read_verified

execution_read_record = extracted_storage.execution_read_record

rejections = []
positive = []

def expect_rejection(label, action):

    try:

        action()

    except (RuntimeError, ValueError, OSError) as error:

        rejections.append(label)

        print(f"REJECTED: {label}: {error}")

    else:

        raise AssertionError(
            f"Unexpected acceptance: {label}"
        )

temp_parent = Path(
    tempfile.gettempdir()
).resolve()

require(
    not temp_parent.is_relative_to(root),
    "Temporary workspace inside repository"
)

storage.checked_directory(temp_parent)

try:

    with tempfile.TemporaryDirectory(
        prefix="qnoid_execution_storage_",
        dir=temp_parent,
    ) as temporary:

        workspace = Path(temporary)

        print("\n=== STORAGE POLICY ISOLATION ===")

        for filename in sorted(EXECUTION_FILES):

            require(
                execution_filename(filename)
                and not storage.valid_filename(filename),
                "Storage policy isolation failed"
            )

            print(f"ISOLATED: {filename}")

        invalid_names = (
            "../JOB.json",
            "..\\JOB.json",
            "job.json",
            "JOB.json.",
            "JOB.json ",
            "plan.json",
            "COMPLETE.json",
            "circuit_000.qpy",
            "UNKNOWN.json",
            "JOB.json:stream",
        )

        payload = storage.canonical_json({
            "schema": "qnoid-mock-storage-test-v1",
            "hardware_authorized": False,
        })

        for filename in invalid_names:

            expect_rejection(
                f"Forbidden filename: {filename}",
                lambda: execution_write(
                    workspace,
                    filename,
                    payload,
                ),
            )

        require(
            not any(workspace.iterdir()),
            "Forbidden filename caused file creation"
        )

        print("\n=== VALID RECORD ROUNDTRIPS ===")

        references = {}

        for filename in sorted(EXECUTION_FILES):

            reference = execution_write(
                workspace,
                filename,
                payload,
            )

            references[filename] = reference

            restored = execution_read_verified(
                workspace,
                filename,
                reference["bytes"],
                reference["sha256"],
            )

            require(
                restored == payload,
                "Record roundtrip mismatch"
            )

            require(
                execution_read_record(
                    workspace,
                    filename,
                ) == bundle.strict_json(payload),
                "Parsed record mismatch"
            )

            positive.append(filename)

            print(f"ROUNDTRIP PASS: {filename}")

        print("\n=== OVERWRITE SAFEGUARDS ===")

        for filename in sorted(EXECUTION_FILES):

            expect_rejection(
                f"Overwrite {filename}",
                lambda: execution_write(
                    workspace,
                    filename,
                    payload,
                ),
            )

        print("\n=== INVALID PAYLOAD SAFEGUARDS ===")

        empty = workspace / "invalid_payloads"
        empty.mkdir()

        invalid_payloads = (
            ("Empty payload", b""),
            ("Mutable payload", bytearray(payload)),
            ("Invalid UTF-8", b'{"x":"\xff"}'),
            ("Duplicate JSON keys", b'{"x":1,"x":2}'),
            ("Noncanonical JSON", b'{"x": 1}'),
            ("Non-object JSON", b"[]"),
            ("Oversized payload",
             b"x" * (MAX_RECORD_BYTES + 1)),
        )

        for label, candidate in invalid_payloads:

            expect_rejection(
                label,
                lambda: execution_write(
                    empty,
                    "JOB.json",
                    candidate,
                ),
            )

        require(
            not any(empty.iterdir()),
            "Invalid payload created a record"
        )

        print("\n=== INDEPENDENT REFERENCE SAFEGUARDS ===")

        expect_rejection(
            "Incorrect expected size",
            lambda: execution_read_verified(
                workspace,
                "JOB.json",
                len(payload) + 1,
                digest(payload),
            ),
        )

        expect_rejection(
            "Incorrect expected fingerprint",
            lambda: execution_read_verified(
                workspace,
                "JOB.json",
                len(payload),
                digest(b"different record"),
            ),
        )

        expect_rejection(
            "Malformed expected fingerprint",
            lambda: execution_read_verified(
                workspace,
                "JOB.json",
                len(payload),
                "invalid",
            ),
        )

        expect_rejection(
            "Boolean expected size",
            lambda: execution_read_verified(
                workspace,
                "JOB.json",
                True,
                digest(payload),
            ),
        )

        print("\n=== FILESYSTEM SAFEGUARDS ===")

        expect_rejection(
            "Missing execution record",
            lambda: execution_read_record(
                empty,
                "JOB.json",
            ),
        )

        substituted = empty / "JOB.json"
        substituted.mkdir()

        expect_rejection(
            "Directory substituted for record",
            lambda: execution_read_record(
                empty,
                "JOB.json",
            ),
        )

        substituted.rmdir()

        os.link(
            workspace / "JOB.json",
            substituted,
        )

        try:

            expect_rejection(
                "Hardlinked execution record",
                lambda: execution_read_record(
                    empty,
                    "JOB.json",
                ),
            )

        finally:

            substituted.unlink()

        print("\n=== CORRUPTION SAFEGUARD ===")

        corrupt = empty / "JOB.json"

        changed = bytearray(payload)
        changed[-1] ^= 1

        with corrupt.open("xb") as stream:

            stream.write(changed)

        expect_rejection(
            "Same-size record corruption",
            lambda: execution_read_verified(
                empty,
                "JOB.json",
                len(payload),
                digest(payload),
            ),
        )

        corrupt.unlink()

        print("\n=== FINAL POSITIVE VERIFICATION ===")

        for filename, reference in references.items():

            require(
                execution_read_verified(
                    workspace,
                    filename,
                    reference["bytes"],
                    reference["sha256"],
                ) == payload,
                "Original record changed"
            )

        require(
            len(rejections) == 28,
            f"Rejection inventory mismatch: "
            f"{len(rejections)}"
        )

        require(
            len(positive) == 3,
            "Positive inventory mismatch"
        )

        print("Original execution records: 3/3 MATCH")

    require(
        not workspace.exists(),
        "Temporary workspace cleanup failed"
    )

finally:

    for name, original in original_functions.items():

        require(
            getattr(storage, name) is original,
            f"Original storage function changed: {name}"
        )

    for path, expected in protected.items():

        require(
            digest(path.read_bytes()) == expected,
            f"Protected dependency changed: {path}"
        )

    print("Original storage functions unchanged: 5/5")
    print("Protected dependencies unchanged: 10/10")

print("\n=== STEP 143A.3G.2B FINAL SUMMARY ===")
print("Permanent dependencies: 10/10 MATCH")
print("Execution filename policy isolation: 3/3")
print("Forbidden filename rejections: 10/10")
print("Valid execution record roundtrips: 3/3")
print("Overwrite rejections: 3/3")
print("Invalid payload rejections: 7/7")
print("Independent reference rejections: 4/4")
print("Filesystem rejections: 3/3")
print("Corruption rejection: 1/1")
print("Total rejection tests: 28/28")
print("Original execution records: 3/3 MATCH")
print("Original storage functions unchanged: 5/5")
print("Protected dependencies unchanged: 10/10")
print("Temporary workspace cleanup: PASS")
print("Permanent files intentionally created: 0")
print("Existing permanent files overwritten: 0")
print("Hardware jobs submitted: 0")

print("\nDEDICATED EXECUTION RECORD STORAGE: PASS")
