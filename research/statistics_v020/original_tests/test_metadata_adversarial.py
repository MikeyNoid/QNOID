from pathlib import Path
from copy import deepcopy
from contextlib import redirect_stdout
import hashlib
import zipfile
import json
import ast
import os
import io
import re

root = Path.cwd()

archive = (
    Path.home() / "Downloads" / "QNOID-main (15).zip"
)

path = root / "qnoid_statistical_report_v010.json"

def require(condition, message):
    if not condition:
        raise ValueError(message)

def digest(data):
    return hashlib.sha256(data).hexdigest()

original = path.read_bytes()
archive_bytes = archive.read_bytes()

require(
    digest(original) ==
    "11d61a5ac7690b5fb836223d1fcba78f40f71088bd907acf92062c2348046904",
    "Original report fingerprint mismatch"
)

require(
    digest(archive_bytes) ==
    "3eafcc6266df37f33d333822286b67f65e1d07ab508b75e1d297f717539dfd4d",
    "Archive fingerprint mismatch"
)

print("ORIGINAL REPORT FINGERPRINT: PASS")
print("TRUSTED ARCHIVE FINGERPRINT: PASS")

command = os.environ["QNOID_METADATA_PROTOTYPE"]

lines = command.splitlines()

require(
    lines[0].strip() == "@'",
    "Unexpected prototype opening"
)

require(
    lines[-1].strip().startswith("'@ |"),
    "Unexpected prototype closing"
)

source = "\n".join(lines[1:-1])

tree = ast.parse(source)

functions = [
    node for node in tree.body
    if isinstance(node, ast.FunctionDef)
    and node.name == "validate_metadata"
]

require(
    len(functions) == 1,
    "Metadata function recovery failed"
)

namespace = {
    "require": require,
    "digest": digest,
    "json": json,
    "re": re
}

exec(
    compile(
        ast.Module(body=functions, type_ignores=[]),
        "<metadata-prototype>",
        "exec"
    ),
    namespace
)

validate_metadata = namespace["validate_metadata"]

print("ORIGINAL METADATA FUNCTION RECOVERED: PASS")

trusted = {}

with zipfile.ZipFile(io.BytesIO(archive_bytes)) as z:
    for entry in z.infolist():
        if entry.is_dir():
            continue

        require(
            entry.filename.startswith("QNOID-main/"),
            "Unexpected archive structure"
        )

        name = entry.filename.removeprefix("QNOID-main/")

        require(
            name not in trusted,
            "Duplicate archive entry"
        )

        trusted[name] = z.read(entry)

require(
    len(trusted) == 89,
    "Unexpected archive inventory"
)

for name, data in trusted.items():
    require(
        (root / name).read_bytes() == data,
        "Repository mismatch: " + name
    )

report = json.loads(original)

def remove_evidence_file(r):
    r["evidence"][0]["sha256"].pop(
        "experiment_005_recovered_raw.json"
    )

def substitute_evidence_file(r):
    files = r["evidence"][0]["sha256"]
    name = next(iter(files))
    fingerprint = files.pop(name)
    files["substituted_evidence.json"] = fingerprint

def invalid_fingerprint(r):
    files = r["evidence"][0]["sha256"]
    files[next(iter(files))] = "invalid"

def altered_fingerprint(r):
    files = r["evidence"][0]["sha256"]
    files[next(iter(files))] = "0" * 64

def path_traversal(r):
    files = r["evidence"][0]["sha256"]
    name = next(iter(files))
    files["../" + name] = files.pop(name)

tests = [
    (
        "Genuine report control",
        lambda r: None,
        None
    ),
    (
        "Altered software name",
        lambda r: r.update(software="Unknown"),
        "Software metadata mismatch: software"
    ),
    (
        "Altered software version",
        lambda r: r.update(version="9.9.9"),
        "Software metadata mismatch: version"
    ),
    (
        "Altered Python version",
        lambda r: r.update(python_version="Unknown"),
        "Software metadata mismatch: python_version"
    ),
    (
        "Altered SciPy version",
        lambda r: r.update(scipy_version="0.0.0"),
        "Software metadata mismatch: scipy_version"
    ),
    (
        "Altered analysis software hash",
        lambda r: r.update(
            analysis_software_sha256="0" * 64
        ),
        "Software metadata mismatch"
    ),
    (
        "Altered verifier hash",
        lambda r: r.update(
            verifier_sha256="0" * 64
        ),
        "Software metadata mismatch"
    ),
    (
        "Altered significance threshold",
        lambda r: r["methodology"].update(alpha=0.5),
        "Methodology metadata mismatch"
    ),
    (
        "False preregistration claim",
        lambda r: r["methodology"].update(
            analysis_type="preregistered"
        ),
        "Methodology metadata mismatch"
    ),
    (
        "Altered correction method",
        lambda r: r["methodology"].update(
            multiple_comparisons="None"
        ),
        "Methodology metadata mismatch"
    ),
    (
        "Missing methodology field",
        lambda r: r["methodology"].pop("test"),
        "Methodology metadata mismatch"
    ),
    (
        "Removed scientific limitation",
        lambda r: r["limitations"].pop(),
        "Scientific limitations mismatch"
    ),
    (
        "False provenance claim",
        lambda r: r["limitations"].__setitem__(
            6, "IBM provenance independently authenticated."
        ),
        "Scientific limitations mismatch"
    ),
    (
        "Missing evidence experiment",
        lambda r: r["evidence"].pop(),
        "Evidence identity mismatch"
    ),
    (
        "Duplicate evidence experiment",
        lambda r: r["evidence"].__setitem__(
            1, deepcopy(r["evidence"][0])
        ),
        "Evidence identity mismatch"
    ),
    (
        "False scientific verification flag",
        lambda r: r["evidence"][0].update(
            scientific_verification=False
        ),
        "Invalid scientific verification status"
    ),
    (
        "Integer substituted for boolean",
        lambda r: r["evidence"][0].update(
            scientific_verification=1
        ),
        "Invalid scientific verification status"
    ),
    (
        "Unexpected evidence metadata",
        lambda r: r["evidence"][0].update(
            unexpected_field=True
        ),
        "Unexpected evidence fields"
    ),
    (
        "Missing recovered raw evidence",
        remove_evidence_file,
        "Evidence membership mismatch"
    ),
    (
        "Substituted evidence filename",
        substitute_evidence_file,
        "Evidence membership mismatch"
    ),
    (
        "Malformed evidence fingerprint",
        invalid_fingerprint,
        "Invalid evidence fingerprint format"
    ),
    (
        "Altered evidence fingerprint",
        altered_fingerprint,
        "Evidence fingerprint mismatch"
    ),
    (
        "Evidence path traversal",
        path_traversal,
        "Evidence membership mismatch"
    ),
    (
        "Incorrect hardware processor",
        lambda r: r["experiments"][0].update(
            backend="ibm_kingston"
        ),
        "Backend identity mismatch"
    ),
    (
        "Incorrect hardware job identity",
        lambda r: r["experiments"][0].update(
            job_id="FABRICATED-JOB-ID"
        ),
        "Hardware job identity mismatch"
    )
]

print("\n=== METADATA ADVERSARIAL TESTS ===")

passed = 0
failures = []

for index, (name, mutate, expected) in enumerate(
    tests, start=1
):

    candidate = deepcopy(report)
    mutate(candidate)

    error = None

    try:
        with redirect_stdout(io.StringIO()):
            validate_metadata(candidate, root, trusted)

    except Exception as exc:
        error = exc

    if expected is None:
        success = error is None
    else:
        success = (
            isinstance(error, ValueError)
            and expected in str(error)
        )

    if success:
        passed += 1
        print(f"{index:02d}. {name}: PASS")

        if error is not None:
            print("    Rejected:", error)

    else:
        failures.append(name)
        print(f"{index:02d}. {name}: FAIL")
        print("    Expected:", expected)
        print("    Received:", repr(error))

unchanged = sum(
    (root / name).is_file()
    and (root / name).read_bytes() == data
    for name, data in trusted.items()
)

overall = (
    passed == len(tests) == 25
    and unchanged == 89
    and path.read_bytes() == original
    and archive.read_bytes() == archive_bytes
)

print("\n=== STEP 140F.2B FINAL SUMMARY ===")
print("TOTAL TEST CASES:", len(tests))
print("TEST CASES PASSED:", f"{passed}/{len(tests)}")
print("FAILED TESTS:", failures)
print("ORIGINAL REPOSITORY UNCHANGED:", f"{unchanged}/89")
print("ORIGINAL REPORT UNCHANGED:", path.read_bytes() == original)
print("TRUSTED ARCHIVE UNCHANGED:", archive.read_bytes() == archive_bytes)
print("FILES MODIFIED: 0")
print("IBM HARDWARE JOBS SUBMITTED: 0")
print("METADATA ADVERSARIAL VALIDATION:", overall)

raise SystemExit(0 if overall else 1)