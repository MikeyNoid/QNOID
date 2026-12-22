from pathlib import Path
from copy import deepcopy
import hashlib
import subprocess
import tempfile
import json
import sys

import argparse

parser = argparse.ArgumentParser(
    description="QNOID standalone statistical regression suite"
)

parser.add_argument(
    "--root",
    type=Path,
    default=Path.cwd()
)

parser.add_argument(
    "--verifier-dir",
    type=Path,
    default=None
)

args = parser.parse_args()

root = args.root.resolve()

staging = (
    args.verifier_dir.resolve()
    if args.verifier_dir is not None
    else root
)


def require(condition, message):
    if not condition:
        raise RuntimeError(message)

def digest(data):
    return hashlib.sha256(data).hexdigest()

def encode(data):
    return (
        json.dumps(
            data,
            indent=2,
            sort_keys=True,
            allow_nan=False
        ) + "\n"
    ).encode("utf-8")

verifier = staging / "qnoid_statistics_verify_v020.py"

manifest_path = (
    staging / "qnoid_statistics_trusted_manifest_v010.json"
)

report_path = root / "qnoid_statistical_report_v010.json"

print("=== INTEGRATED ADVERSARIAL PREFLIGHT ===")

expected = {
    verifier:
        "e488b3d19f13e2aa848897311d9beae1135dc6e489c0f952bdf6bc31af83d803",
    manifest_path:
        "5cf37a4a5ee447d81ec1a22fd84ee3c10f05cef38885b41aa269be83270a47c2",
    report_path:
        "11d61a5ac7690b5fb836223d1fcba78f40f71088bd907acf92062c2348046904",
}

for path, fingerprint in expected.items():

    require(
        digest(path.read_bytes()) == fingerprint,
        "Preflight fingerprint mismatch: " + path.name
    )

    print(path.name, "| FINGERPRINT: PASS")

protected_staged = {
    verifier: verifier.read_bytes(),
    manifest_path: manifest_path.read_bytes(),
    report_path: report_path.read_bytes(),
    Path(__file__).resolve(): Path(__file__).resolve().read_bytes()
}

trusted_manifest = json.loads(manifest_path.read_bytes())

records = dict(trusted_manifest["software"])

for files in trusted_manifest["evidence"].values():

    for filename, record in files.items():

        require(
            filename not in records,
            "Duplicate trusted filename"
        )

        records[filename] = record

require(
    len(records) == 18,
    "Unexpected trusted input inventory"
)

protected = {}

for filename, record in records.items():

    require(
        Path(filename).name == filename,
        "Unsafe trusted filename"
    )

    data = (root / filename).read_bytes()

    require(
        digest(data) == record["sha256"]
        and len(data) == record["bytes"],
        "Trusted input mismatch: " + filename
    )

    protected[filename] = data

print("TRUSTED INPUTS VERIFIED: 18/18")
print("PROTECTED VERIFICATION FILES:", len(protected_staged))

original = json.loads(report_path.read_bytes())
manifest = json.loads(manifest_path.read_bytes())

cases = []

def add(label, mutate, expected_error):

    candidate = deepcopy(original)
    mutate(candidate)

    cases.append(
        (label, encode(candidate), expected_error)
    )

add(
    "Missing experiment",
    lambda r: r["experiments"].pop(),
    "Experiments: Missing or unexpected identities"
)

add(
    "Duplicate experiment",
    lambda r: r["experiments"].append(
        deepcopy(r["experiments"][0])
    ),
    "Experiments: Duplicate identities"
)

add(
    "Missing group",
    lambda r: r["experiments"][0]["groups"].pop("worst"),
    "Unexpected or missing fields"
)

add(
    "Boolean witness score",
    lambda r: r["experiments"][0]["groups"]["best"].update(
        score=True
    ),
    "Invalid numeric value"
)

add(
    "Inflated witness score",
    lambda r: r["experiments"][0]["groups"]["best"].update(
        score=1.99
    ),
    "Score mismatch"
)

add(
    "Altered sampling variance",
    lambda r: r["experiments"][0]["groups"]["best"].update(
        sampling_variance=0.001
    ),
    "Variance mismatch"
)

add(
    "Altered relative improvement",
    lambda r: r["experiments"][0].update(
        relative_default_improvement_percent=99.0
    ),
    "Relative improvement mismatch"
)

add(
    "Missing default comparison",
    lambda r: r["default_comparisons"].pop(),
    "Missing or unexpected identities"
)

add(
    "Duplicate random comparison",
    lambda r: r["exploratory_random_comparisons"].append(
        deepcopy(r["exploratory_random_comparisons"][0])
    ),
    "Duplicate identities"
)

add(
    "Altered standard error",
    lambda r: r["default_comparisons"][0].update(
        se=0.5
    ),
    "Mismatch:"
)

add(
    "Altered z statistic",
    lambda r: r["default_comparisons"][0].update(
        z=99.0
    ),
    "Mismatch:"
)

add(
    "Altered p-value",
    lambda r: r["default_comparisons"][0].update(
        p=0.0
    ),
    "Mismatch:"
)

add(
    "Altered confidence interval",
    lambda r: r["default_comparisons"][0].update(
        upper=1.0
    ),
    "Mismatch:"
)

add(
    "Altered Holm correction",
    lambda r: r["default_comparisons"][0].update(
        holm_p=0.99
    ),
    "Holm correction mismatch"
)

add(
    "Altered summary count",
    lambda r: r["summary"].update(
        verified_experiments=99
    ),
    "Summary mismatch: verified_experiments"
)

add(
    "Float summary count",
    lambda r: r["summary"].update(
        verified_experiments=5.0
    ),
    "Summary mismatch: verified_experiments"
)

add(
    "Altered mean improvement",
    lambda r: r["summary"].update(
        mean_relative_default_improvement_percent=99.0
    ),
    "Summary mismatch"
)

add(
    "Missing summary field",
    lambda r: r["summary"].pop("verified_experiments"),
    "Summary field mismatch"
)

add(
    "Altered software version",
    lambda r: r.update(version="9.9.9"),
    "Software metadata mismatch"
)

add(
    "Altered significance threshold",
    lambda r: r["methodology"].update(alpha=0.5),
    "Methodology metadata mismatch"
)

add(
    "Removed scientific limitation",
    lambda r: r["limitations"].pop(),
    "Scientific limitations mismatch"
)

add(
    "False scientific verification flag",
    lambda r: r["evidence"][0].update(
        scientific_verification=False
    ),
    "Invalid scientific verification status"
)

add(
    "Altered hardware job identity",
    lambda r: r["experiments"][0].update(
        job_id="FABRICATED-JOB"
    ),
    "Hardware job identity mismatch"
)

add(
    "Missing evidence membership",
    lambda r: r["evidence"][0]["sha256"].pop(
        next(iter(r["evidence"][0]["sha256"]))
    ),
    "Evidence membership mismatch"
)

add(
    "Altered evidence fingerprint",
    lambda r: r["evidence"][0]["sha256"].update({
        next(iter(r["evidence"][0]["sha256"])): "0" * 64
    }),
    "Evidence fingerprint mismatch"
)

cases.extend([
    (
        "Duplicate JSON key",
        b'{"a":1,"a":2}',
        "Duplicate JSON key"
    ),
    (
        "NaN JSON value",
        b'{"a":NaN}',
        "Invalid JSON constant"
    ),
    (
        "Infinity JSON value",
        b'{"a":Infinity}',
        "Invalid JSON constant"
    ),
    (
        "Nested numerical overflow",
        b'{"a":[{"b":1e999}]}',
        "Non-finite JSON number"
    ),
    (
        "Malformed JSON",
        b'{"a":',
        "JSONDecodeError"
    )
])

require(len(cases) == 30, "Unexpected report test count")

passed = 0
executed = 0

with tempfile.TemporaryDirectory(
    prefix="QNOID-v020-adversarial-"
) as temporary:

    temp = Path(temporary)
    candidate_path = temp / "candidate.json"

    def run_case(
        label,
        payload,
        expected_error=None,
        mode="candidate",
        input_root=root,
        input_manifest=manifest_path
    ):

        global passed, executed

        candidate_path.write_bytes(payload)

        result = subprocess.run(
            [
                sys.executable,
                str(verifier),
                "--root", str(input_root),
                "--report", str(candidate_path),
                "--manifest", str(input_manifest),
                "--mode", mode
            ],
            capture_output=True,
            text=True,
            timeout=120
        )

        executed += 1

        if expected_error is None:

            success = (
                result.returncode == 0
                and "STATISTICAL VERIFICATION: PASS"
                in result.stdout
            )

        else:

            success = (
                result.returncode == 1
                and "VERIFICATION FAILED:" in result.stderr
                and expected_error in result.stderr
                and "STATISTICAL VERIFICATION: PASS"
                not in result.stdout
            )

        print(
            f"{executed:02d}",
            label,
            "|", "PASS" if success else "FAIL",
            "| EXIT:", result.returncode
        )

        if result.stderr:
            print("   ", result.stderr.strip())

        if not success:
            print("UNEXPECTED STDOUT:")
            print(result.stdout)

        require(success, "Regression failure: " + label)

        passed += 1

    print("\n=== VALID CONTROL TESTS ===")

    run_case(
        "Original historical report",
        report_path.read_bytes(),
        mode="historical"
    )

    run_case(
        "Original candidate report",
        report_path.read_bytes()
    )

    compact = json.dumps(
        original,
        separators=(",", ":"),
        allow_nan=False
    ).encode("utf-8")

    require(
        digest(compact) != digest(report_path.read_bytes()),
        "Reformatted control fingerprint did not change"
    )

    run_case(
        "Reformatted equivalent candidate",
        compact
    )

    run_case(
        "Reformatted historical report rejected",
        compact,
        "Historical report fingerprint mismatch",
        mode="historical"
    )

    print("\n=== REPORT ADVERSARIAL TESTS ===")

    for label, payload, expected_error in cases:

        run_case(
            label,
            payload,
            expected_error
        )

    print("\n=== TRUST ANCHOR ADVERSARIAL TESTS ===")

    altered_manifest = deepcopy(manifest)

    altered_manifest["dataset"] = "FABRICATED DATASET"

    fake_manifest = temp / "altered_manifest.json"

    fake_manifest.write_bytes(encode(altered_manifest))

    run_case(
        "Altered trusted manifest",
        report_path.read_bytes(),
        "Trusted manifest fingerprint mismatch",
        input_manifest=fake_manifest
    )

    copied_root = temp / "evidence_copy"
    copied_root.mkdir()

    filenames = [
        filename
        for files in manifest["evidence"].values()
        for filename in files
    ]

    filenames.extend(manifest["software"])

    require(len(set(filenames)) == 18, "Unexpected input inventory")

    for filename in filenames:

        (copied_root / filename).write_bytes(
            (root / filename).read_bytes()
        )

    run_case(
        "Genuine copied evidence control",
        report_path.read_bytes(),
        input_root=copied_root
    )

    evidence_name = (
        "experiment_009_results_20261221T212325500377Z.json"
    )

    copied_evidence = copied_root / evidence_name

    genuine_bytes = copied_evidence.read_bytes()

    altered_evidence = json.loads(genuine_bytes)

    bits = altered_evidence[
        "measurements"
    ]["best"]["X"]["bitstrings"]

    bits[0] = "01" if bits[0] != "01" else "00"

    copied_evidence.write_bytes(encode(altered_evidence))

    altered_hash = digest(copied_evidence.read_bytes())

    require(
        altered_hash != digest(genuine_bytes),
        "Evidence mutation did not change fingerprint"
    )

    run_case(
        "Altered experimental evidence",
        report_path.read_bytes(),
        "Trusted evidence mismatch",
        input_root=copied_root
    )

    coordinated_report = deepcopy(original)

    for entry in coordinated_report["evidence"]:

        if entry["experiment"] == "009":
            entry["sha256"][evidence_name] = altered_hash

    run_case(
        "Altered evidence and matching report fingerprint",
        encode(coordinated_report),
        "Trusted evidence mismatch",
        input_root=copied_root
    )

    coordinated_manifest = deepcopy(manifest)

    coordinated_manifest["evidence"]["009"][evidence_name] = {
        "sha256": altered_hash,
        "bytes": copied_evidence.stat().st_size
    }

    fake_manifest.write_bytes(
        encode(coordinated_manifest)
    )

    run_case(
        "Coordinated evidence report and manifest tampering",
        encode(coordinated_report),
        "Trusted manifest fingerprint mismatch",
        input_root=copied_root,
        input_manifest=fake_manifest
    )

    copied_evidence.write_bytes(genuine_bytes)

    software_path = copied_root / "qnoid_statistics_v010.py"

    software_path.write_bytes(
        software_path.read_bytes() + b"\n# TAMPERED\n"
    )

    run_case(
        "Altered analysis software",
        report_path.read_bytes(),
        "Trusted software mismatch",
        input_root=copied_root
    )


    print("\n=== EXTENDED REPORT TESTS ===")

    reordered = deepcopy(original)

    reordered["experiments"].reverse()
    reordered["evidence"].reverse()
    reordered["default_comparisons"].reverse()
    reordered["exploratory_random_comparisons"].reverse()

    run_case(
        "Reordered equivalent candidate",
        encode(reordered)
    )

    run_case(
        "Nested duplicate JSON key",
        b'{"a":{"b":1,"b":2}}',
        "Duplicate JSON key"
    )

    run_case(
        "Negative numerical overflow",
        b'{"a":-1e999}',
        "Non-finite JSON number"
    )

    run_case(
        "Negative Infinity JSON value",
        b'{"a":-Infinity}',
        "Invalid JSON constant"
    )

    run_case(
        "Array numerical overflow",
        b'{"a":[1e999]}',
        "Non-finite JSON number"
    )

    def extended_report(label, mutate, expected_error):

        altered = deepcopy(original)
        mutate(altered)

        run_case(
            label,
            encode(altered),
            expected_error
        )

    extended_report(
        "Unexpected top-level report field",
        lambda r: r.update(unexpected_field=True),
        "Unexpected or missing fields"
    )

    extended_report(
        "Incorrect processor identity",
        lambda r: r["experiments"][0].update(
            backend="fabricated_backend"
        ),
        "Backend"
    )

    extended_report(
        "Unexpected group identity",
        lambda r: r["experiments"][0]["groups"].update(
            fabricated=deepcopy(
                r["experiments"][0]["groups"]["best"]
            )
        ),
        "Unexpected or missing fields"
    )

    extended_report(
        "Negative sampling variance",
        lambda r: r["experiments"][0]["groups"]["best"].update(
            sampling_variance=-0.01
        ),
        "variance"
    )

    extended_report(
        "Boolean aggregate count",
        lambda r: r["summary"].update(
            verified_experiments=True
        ),
        "Summary mismatch"
    )

    extended_report(
        "Unexpected aggregate field",
        lambda r: r["summary"].update(
            fabricated_count=100
        ),
        "Summary field mismatch"
    )

    extended_report(
        "Inflated expanded random-control score",
        lambda r: next(
            e for e in r["experiments"]
            if e["experiment"] == "009"
        )["groups"]["random_05"].update(
            score=1.999
        ),
        "Score mismatch"
    )

    extended_report(
        "Altered expanded random-mean difference",
        lambda r: next(
            c for c in r["exploratory_random_comparisons"]
            if c["experiment"] == "009"
            and c["comparison"] == "random_mean"
        ).update(difference=0.05),
        "Mismatch:"
    )

    extended_report(
        "Altered significant random comparison count",
        lambda r: r["summary"].update(
            significant_positive_random=10
        ),
        "Summary mismatch"
    )

    extended_report(
        "Integer scientific verification flag",
        lambda r: r["evidence"][0].update(
            scientific_verification=1
        ),
        "Invalid scientific verification status"
    )

    extended_report(
        "Altered analysis software fingerprint",
        lambda r: r.update(
            analysis_software_sha256="0" * 64
        ),
        "Software metadata mismatch"
    )

    print("\n=== EXTENDED TRUST ANCHOR TESTS ===")

    for filename in filenames:

        (copied_root / filename).write_bytes(
            (root / filename).read_bytes()
        )

    missing_evidence = copied_root / evidence_name

    saved_evidence = missing_evidence.read_bytes()
    missing_evidence.unlink()

    run_case(
        "Missing trusted evidence file",
        report_path.read_bytes(),
        "FileNotFoundError",
        input_root=copied_root
    )

    missing_evidence.write_bytes(saved_evidence)

    missing_software = copied_root / "qnoid_statistics_v010.py"

    saved_software = missing_software.read_bytes()
    missing_software.unlink()

    run_case(
        "Missing trusted software file",
        report_path.read_bytes(),
        "FileNotFoundError",
        input_root=copied_root
    )

    missing_software.write_bytes(saved_software)

    run_case(
        "Restored copied evidence and software",
        report_path.read_bytes(),
        input_root=copied_root
    )

    print("\n=== EXTENDED COMMAND-LINE TEST ===")

    invalid_mode = subprocess.run(
        [
            sys.executable,
            str(verifier),
            "--root", str(root),
            "--report", str(report_path),
            "--manifest", str(manifest_path),
            "--mode", "fabricated_mode"
        ],
        capture_output=True,
        text=True,
        timeout=120
    )

    executed += 1

    success = (
        invalid_mode.returncode == 2
        and "invalid choice" in invalid_mode.stderr
        and "STATISTICAL VERIFICATION: PASS"
        not in invalid_mode.stdout
    )

    print(
        f"{executed:02d}",
        "Invalid verification mode",
        "|", "PASS" if success else "FAIL",
        "| EXIT:", invalid_mode.returncode
    )

    if invalid_mode.stderr:
        print(invalid_mode.stderr.strip())

    require(success, "Invalid mode regression failed")

    passed += 1

    temporary_path = temp

require(
    not temporary_path.exists(),
    "Temporary test directory not removed"
)

repository_unchanged = sum(
    (root / filename).read_bytes() == data
    for filename, data in protected.items()
)

staged_unchanged = sum(
    path.read_bytes() == data
    for path, data in protected_staged.items()
)

require(repository_unchanged == 18, "Trusted input changed")
require(staged_unchanged == 4, "Protected verification file changed")


require(
    executed == passed == 60,
    "Unexpected regression test total"
)

print("\n=== EXTENDED REGRESSION FINAL SUMMARY ===")
print("VALID CONTROL TESTS: 4/4")
print("REPORT ADVERSARIAL TESTS: 30/30")
print("TRUST ANCHOR TESTS: 6/6")
print("EXTENDED TESTS: 20/20")
print("TOTAL TEST CASES PASSED:", f"{passed}/{executed}")
print("TRUSTED INPUTS UNCHANGED:", f"{repository_unchanged}/18")
print("PROTECTED VERIFICATION FILES UNCHANGED:", f"{staged_unchanged}/4")
print("EXTERNAL ZIP ARCHIVE REQUIRED: False")
print("TEMPORARY TEST DIRECTORY REMOVED: True")
print("IBM HARDWARE JOBS SUBMITTED: 0")
print("INTEGRATED ADVERSARIAL REGRESSION: PASS")
