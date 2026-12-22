from pathlib import Path
import hashlib
import subprocess
import tempfile
import zipfile
import sys

root = Path.cwd()

archive = (
    Path.home() / "Downloads" / "QNOID-main (15).zip"
)

software = root / "qnoid_statistics_v010.py"
report = root / "qnoid_statistical_report_v010.json"

def digest(data):
    return hashlib.sha256(data).hexdigest()

def require(condition, message):
    if not condition:
        raise RuntimeError(message)

require(
    digest(archive.read_bytes()) ==
    "3eafcc6266df37f33d333822286b67f65e1d07ab508b75e1d297f717539dfd4d",
    "Archive fingerprint mismatch"
)

require(
    digest(software.read_bytes()) ==
    "b3f400093169f276d5648dec54ef2475d7d8627f2241ab11ddac3a2a82b61c09",
    "Software fingerprint mismatch"
)

original = report.read_bytes()

require(
    digest(original) ==
    "11d61a5ac7690b5fb836223d1fcba78f40f71088bd907acf92062c2348046904",
    "Report fingerprint mismatch"
)

protected = {}

with zipfile.ZipFile(archive) as z:
    for entry in z.infolist():
        if entry.is_dir():
            continue

        filename = entry.filename.removeprefix("QNOID-main/")
        local = root / filename
        archived = z.read(entry)

        require(
            local.is_file()
            and local.read_bytes() == archived,
            "Repository mismatch: " + filename
        )

        protected[local] = digest(archived)

require(
    len(protected) == 89,
    "Unexpected repository file count"
)

print("ARCHIVE FINGERPRINT: PASS")
print("SOFTWARE FINGERPRINT: PASS")
print("ORIGINAL REPORT FINGERPRINT: PASS")
print("PROTECTED REPOSITORY FILES: 89/89")

with tempfile.TemporaryDirectory(
    prefix="QNOID-statistics-reproduction-"
) as directory:

    destination = (
        Path(directory) / "reproduced_report.json"
    )

    command = [
        sys.executable,
        str(software),
        "--output",
        str(destination)
    ]

    print("\n=== TEST 1: COMPLETE REPORT REPRODUCTION ===")

    result = subprocess.run(
        command,
        cwd=root,
        capture_output=True,
        text=True
    )

    print("ANALYSIS EXIT CODE:", result.returncode)

    if result.returncode != 0:
        print(result.stdout)
        print(result.stderr)
        raise RuntimeError("Statistical analysis failed")

    require(
        destination.is_file(),
        "Reproduced report missing"
    )

    reproduced = destination.read_bytes()

    print("ORIGINAL SIZE:", len(original))
    print("REPRODUCED SIZE:", len(reproduced))
    print("ORIGINAL SHA256:", digest(original))
    print("REPRODUCED SHA256:", digest(reproduced))

    identical = reproduced == original

    print("BYTE-FOR-BYTE IDENTICAL:", identical)

    require(
        identical,
        "Reproduced report differs from original"
    )

    print("REPORT REPRODUCTION: PASS")

    print("\n=== TEST 2: OVERWRITE PROTECTION ===")

    repeated = subprocess.run(
        command,
        cwd=root,
        capture_output=True,
        text=True
    )

    print("REPEATED ANALYSIS EXIT CODE:", repeated.returncode)

    refused = (
        repeated.returncode != 0
        and "RuntimeError: Output file already exists" in repeated.stderr
    )

    unchanged = destination.read_bytes() == reproduced

    print("EXISTING OUTPUT REFUSED:", refused)
    print("EXISTING OUTPUT UNCHANGED:", unchanged)

    if not refused:
        print(repeated.stdout)
        print(repeated.stderr)

    require(
        refused and unchanged,
        "Overwrite protection test failed"
    )

    print("OVERWRITE PROTECTION: PASS")

print("\n=== FINAL REPOSITORY INTEGRITY ===")

verified = 0
mismatches = []

for path, fingerprint in protected.items():
    if path.is_file() and digest(path.read_bytes()) == fingerprint:
        verified += 1
    else:
        mismatches.append(str(path.relative_to(root)))

overall = (
    verified == 89
    and not mismatches
    and identical
    and refused
    and unchanged
)

print("PROTECTED FILES UNCHANGED:", f"{verified}/89")
print("MISMATCHES:", mismatches)
print("TEMPORARY TEST DIRECTORY REMOVED: True")

print("\n=== STEP 140E.2 FINAL SUMMARY ===")
print("REPORT REPRODUCTION: PASS")
print("OVERWRITE PROTECTION: PASS")
print("REPRODUCIBILITY TESTS PASSED: 2/2")
print("PERMANENT REPOSITORY FILES MODIFIED: 0")
print("IBM HARDWARE JOBS SUBMITTED: 0")
print("FULL REPRODUCIBILITY VALIDATION:", overall)

raise SystemExit(0 if overall else 1)