from pathlib import Path
from copy import deepcopy
import hashlib
import tempfile
import subprocess
import shutil
import json
import sys

root = Path.cwd()

report = root / "qnoid_statistical_report_v010.json"
validator = root / "tests/test_statistics_independent_v010.py"

expected_report = (
    "11d61a5ac7690b5fb836223d1fcba78f40f71088bd907acf92062c2348046904"
)

expected_validator = (
    "d3fa02b46515068934e794f7ef8334d9c4c5ca253af7f0d4724466b5c57c7d5d"
)

def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

if digest(report) != expected_report:
    raise RuntimeError("Original report fingerprint mismatch")

if digest(validator) != expected_validator:
    raise RuntimeError("Validator fingerprint mismatch")

source = validator.read_text(encoding="utf-8")
original = json.loads(report.read_text(encoding="utf-8"))

if source.count(expected_report) != 1:
    raise RuntimeError("Unexpected validator fingerprint structure")

protected = set([report, validator])

for evidence in original["evidence"]:
    for filename in evidence["sha256"]:
        protected.add(root / filename)

protected.add(root / "qnoid_statistics_v010.py")
protected.add(root / "qnoid_science_verify_v030.py")

before = {path: digest(path) for path in protected}

def change_group(data, field):
    data["experiments"][0]["groups"]["best"][field] += 0.01

def change_comparison(data, field):
    data["default_comparisons"][0][field] += 0.01

def change_random_mean(data):
    row = next(
        r for r in data["exploratory_random_comparisons"]
        if r["comparison"] == "random_mean"
    )
    row["difference"] += 0.01

def change_evidence(data):
    fingerprints = data["evidence"][0]["sha256"]
    filename = next(iter(fingerprints))
    fingerprints[filename] = "0" * 64

def change_software(data):
    data["analysis_software_sha256"] = "0" * 64

cases = [
    ("Valid control", None, False, None),
    ("Fingerprint tampering",
     lambda d: change_comparison(d, "difference"),
     False, "Statistical report fingerprint mismatch"),
    ("Witness score",
     lambda d: change_group(d, "score"),
     True, "Score mismatch"),
    ("Sampling variance",
     lambda d: change_group(d, "sampling_variance"),
     True, "Variance mismatch"),
]

for field in (
    "difference", "se", "z", "p", "lower", "upper"
):
    cases.append((
        "Incorrect " + field,
        lambda d, f=field: change_comparison(d, f),
        True,
        "Mismatch: 005 default " + field
    ))

cases.extend([
    ("Holm correction",
     lambda d: change_comparison(d, "holm_p"),
     True, "Holm correction mismatch"),
    ("Random mean comparison",
     change_random_mean,
     True, "Mismatch: 009 random_mean difference"),
    ("Evidence fingerprint",
     change_evidence,
     True, "Evidence fingerprint mismatch"),
    ("Software fingerprint",
     change_software,
     True, "Analysis software fingerprint mismatch")
])

passed = 0

with tempfile.TemporaryDirectory(
    prefix="QNOID-statistics-adversarial-"
) as temporary:

    folder = Path(temporary)

    for path in protected:
        if path not in (report, validator):
            shutil.copy2(path, folder / path.name)

    temp_report = folder / report.name
    temp_validator = folder / validator.name

    for index, case in enumerate(cases, 1):
        name, mutation, rehash, expected_error = case

        if mutation is None:
            shutil.copy2(report, temp_report)
        else:
            data = deepcopy(original)
            mutation(data)

            temp_report.write_text(
                json.dumps(data, indent=2, sort_keys=True),
                encoding="utf-8"
            )

        test_source = source

        if rehash:
            test_source = source.replace(
                expected_report, digest(temp_report), 1
            )

        temp_validator.write_text(
            test_source, encoding="utf-8"
        )

        result = subprocess.run(
            [sys.executable, str(temp_validator)],
            cwd=folder,
            capture_output=True,
            text=True,
            timeout=60
        )

        output = result.stdout + result.stderr

        if expected_error is None:
            success = (
                result.returncode == 0
                and "INDEPENDENT STATISTICAL VALIDATION PASS: True"
                in output
            )
        else:
            success = (
                result.returncode != 0
                and expected_error in output
            )

        print(
            f"{index:02d}. {name}: "
            f"{'PASS' if success else 'FAIL'}"
        )

        if success:
            passed += 1
        else:
            print(output)

unchanged = sum(
    path.is_file() and digest(path) == fingerprint
    for path, fingerprint in before.items()
)

overall = (
    passed == len(cases)
    and unchanged == len(before)
)

print("\n=== STATISTICAL ADVERSARIAL TEST SUMMARY ===")
print("TEST CASES:", len(cases))
print("TESTS PASSED:", passed)
print("TESTS FAILED:", len(cases) - passed)
print("PROTECTED FILES UNCHANGED:",
      f"{unchanged}/{len(before)}")
print("STATISTICAL ADVERSARIAL TEST PASS:", overall)

sys.exit(0 if overall else 1)
