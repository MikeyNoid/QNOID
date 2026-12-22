from pathlib import Path
import hashlib
import subprocess
import tempfile
import zipfile
import json
import sys
import io

root = Path.cwd()

archive = (
    Path.home() / "Downloads" / "QNOID-main (15).zip"
)

def digest(data):
    return hashlib.sha256(data).hexdigest()

def require(condition, message):
    if not condition:
        raise RuntimeError(message)

archive_bytes = archive.read_bytes()

require(
    digest(archive_bytes) ==
    "3eafcc6266df37f33d333822286b67f65e1d07ab508b75e1d297f717539dfd4d",
    "Archive fingerprint mismatch"
)

repository = {}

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
            name not in repository,
            "Duplicate archive entry"
        )

        repository[name] = z.read(entry)

require(
    len(repository) == 89,
    "Unexpected repository inventory"
)

for name, data in repository.items():
    require(
        (root / name).read_bytes() == data,
        "Local repository mismatch: " + name
    )

print("ARCHIVE FINGERPRINT: PASS")
print("ORIGINAL REPOSITORY VERIFIED: 89/89")

target_name = (
    "experiment_009_results_20261221T212325500377Z.json"
)

sidecar_name = str(
    Path(target_name).with_suffix(".sha256")
)

require(
    target_name in repository
    and sidecar_name in repository,
    "Required evidence files missing"
)

passed = 0

with tempfile.TemporaryDirectory(
    prefix="QNOID-statistics-tampering-"
) as directory:

    sandbox = Path(directory)

    for name, data in repository.items():
        destination = sandbox / name
        destination.parent.mkdir(
            parents=True,
            exist_ok=True
        )
        destination.write_bytes(data)

    print("ISOLATED REPOSITORY CREATED: 89/89")

    software = sandbox / "qnoid_statistics_v010.py"
    target = sandbox / target_name
    sidecar = sandbox / sidecar_name

    original_target = target.read_bytes()
    original_sidecar = sidecar.read_bytes()

    def run_analysis(label):
        output = sandbox / f"test_output_{label}.json"

        require(
            not output.exists(),
            "Unexpected existing test output"
        )

        result = subprocess.run(
            [
                sys.executable,
                str(software),
                "--output",
                str(output)
            ],
            cwd=sandbox,
            capture_output=True,
            text=True
        )

        return result, output

    print("\n=== TEST 1: GENUINE EVIDENCE CONTROL ===")

    result, output = run_analysis("genuine")

    print("EXIT CODE:", result.returncode)

    if result.returncode != 0:
        print(result.stdout)
        print(result.stderr)

    require(
        result.returncode == 0
        and output.is_file(),
        "Genuine control failed"
    )

    require(
        output.read_bytes()
        == repository["qnoid_statistical_report_v010.json"],
        "Genuine report reproduction mismatch"
    )

    passed += 1

    print("GENUINE CONTROL: PASS")

    print("\n=== TEST 2: MODIFIED EVIDENCE ===")

    altered = json.loads(original_target)

    measurement = altered["measurements"]["best"]["X"]

    original_bit = measurement["bitstrings"][0]

    replacement = (
        "01" if original_bit in ("00", "11")
        else "00"
    )

    measurement["bitstrings"][0] = replacement

    target.write_bytes(
        (
            json.dumps(
                altered,
                indent=2,
                allow_nan=False
            ) + "\n"
        ).encode("utf-8")
    )

    require(
        target.read_bytes() != original_target,
        "Evidence mutation failed"
    )

    require(
        sidecar.read_bytes() == original_sidecar,
        "Original fingerprint unexpectedly changed"
    )

    print("ORIGINAL BITSTRING:", original_bit)
    print("ALTERED BITSTRING:", replacement)
    print("ORIGINAL FINGERPRINT RETAINED: True")

    result, output = run_analysis("original_hash")

    print("EXIT CODE:", result.returncode)
    print("OUTPUT CREATED:", output.exists())
    print("REJECTION OUTPUT:")
    print(result.stdout[-3000:])
    print(result.stderr[-3000:])

    require(
        result.returncode != 0
        and not output.exists(),
        "Modified evidence was not rejected"
    )

    passed += 1

    print("MODIFIED EVIDENCE REJECTION: PASS")

    print("\n=== TEST 3: REHASHED MODIFIED EVIDENCE ===")

    old_hash = digest(original_target)
    new_hash = digest(target.read_bytes())

    sidecar_text = original_sidecar.decode("utf-8")

    import re

    updated, replacements = re.subn(
        re.escape(old_hash),
        new_hash,
        sidecar_text,
        flags=re.IGNORECASE
    )

    require(
        replacements == 1,
        "Unexpected fingerprint replacement count"
    )

    sidecar.write_bytes(updated.encode("utf-8"))

    require(
        new_hash in sidecar.read_text(encoding="utf-8"),
        "Updated fingerprint missing"
    )

    print("ALTERED EVIDENCE SHA256:", new_hash)
    print("SIDECAR FINGERPRINT UPDATED: True")

    result, output = run_analysis("updated_hash")

    print("EXIT CODE:", result.returncode)
    print("OUTPUT CREATED:", output.exists())
    print("REJECTION OUTPUT:")
    print(result.stdout[-3000:])
    print(result.stderr[-3000:])

    require(
        result.returncode != 0
        and not output.exists(),
        "Rehashed modified evidence was not rejected"
    )

    passed += 1

    print("REHASHED EVIDENCE REJECTION: PASS")

print("\n=== ORIGINAL REPOSITORY INTEGRITY ===")

unchanged = sum(
    (root / name).is_file()
    and (root / name).read_bytes() == data
    for name, data in repository.items()
)

overall = (
    passed == 3
    and unchanged == 89
    and archive.read_bytes() == archive_bytes
)

print("TEST CASES PASSED:", f"{passed}/3")
print("ORIGINAL REPOSITORY UNCHANGED:", f"{unchanged}/89")
print("TRUSTED ARCHIVE UNCHANGED:",
      archive.read_bytes() == archive_bytes)
print("TEMPORARY TEST DIRECTORY REMOVED:",
      not sandbox.exists())
print("IBM HARDWARE JOBS SUBMITTED: 0")
print("EVIDENCE TAMPERING VALIDATION:", overall)

raise SystemExit(0 if overall else 1)