from pathlib import Path
import hashlib
import json
import ast
import tempfile
import subprocess
import sys
import zipfile
import io

root = Path.cwd()

def require(condition, message):
    if not condition:
        raise RuntimeError(message)

def digest(data):
    return hashlib.sha256(data).hexdigest()

require(
    root.resolve() == (Path.home() / "QNOID").resolve(),
    "Incorrect working directory"
)

print("=== EXPERIMENT 011 STANDALONE REPRODUCIBILITY TEST ===")

archive = Path.home() / "Downloads" / "QNOID-main (18).zip"
archive_data = archive.read_bytes()

require(
    digest(archive_data) ==
    "685641163005342ae91663765d53270665ad9dc5b54d563299279f98a8bd4338",
    "Trusted archive fingerprint mismatch"
)

protected = {}

print("\n=== HISTORICAL REPOSITORY PREFLIGHT ===")

with zipfile.ZipFile(io.BytesIO(archive_data)) as z:

    require(z.testzip() is None, "Archive CRC failure")

    for member in z.infolist():

        if member.is_dir():
            continue

        require(
            member.filename.startswith("QNOID-main/"),
            "Unexpected archive path"
        )

        name = member.filename.removeprefix("QNOID-main/")
        path = root / name

        require(
            path.resolve().is_relative_to(root.resolve()),
            "Unsafe archive path"
        )

        require(path not in protected, "Duplicate archive entry")

        data = z.read(member)

        require(
            path.read_bytes() == data,
            "Historical file mismatch: " + name
        )

        protected[path] = data

        print("PREFLIGHT PASS:", name)

require(len(protected) == 143, "Historical inventory mismatch")

stamp = "20261222T211521398187Z"

pins = {
    "experiment_011_preexecution_protocol.json":
        "b433cd1483b1f7b7078ec433030e6748f81fbb983e3bcb1c1f637294b254bfa7",
    "experiment_011_preexecution_protocol.sha256":
        "b5ab4e122f0ea91217e4e4595f98dcf02fe21d95dd8863bd71733d1b8b786545",
    f"experiment_011_plan_{stamp}.json":
        "44cb563974b93ca307e360847e5cd80c728409467f129461b1683baac0f18cef",
    f"experiment_011_plan_{stamp}.sha256":
        "e9a3e3438487fc2b1014aa2227cda2002c3db49f7ab7a55262402bd9b66a8c96",
    f"experiment_011_job_{stamp}.json":
        "9f699088bf462bdcb73c650efb4173c38c26e65f58b8fab3b9b7065245e21c7e",
    f"experiment_011_job_{stamp}.sha256":
        "23bad7c49f7ad8c56dd561f9d3a639754a405d91d5758387d1f082d557b3bdaf",
    f"experiment_011_results_{stamp}.json":
        "9187a8863b5063b14ee6f53c2c8b77b1894cace33dfdf71ef7fe050803a550ca",
    f"experiment_011_results_{stamp}.sha256":
        "ebf52c7d28b8e6383580f1dd32ae27ac06ede09ecb25b0fbc8245e425d30aec5",
    "experiment_011_statistical_report_v010.json":
        "8c8da0beeac3ee38e3ac27b33c1174c9b4ab907bdeb515c9a6563eeeb78fa2e4",
    "experiment_011_statistical_report_v010.sha256":
        "cdfdb6c58412a7d04ca3e5632216d35e49a10fb45c9436821f9db9ab67a82c86",
    "experiment_011_statistical_analysis_original.py":
        "89acd4ce598122b1ef2637c4c82f46baa5d6f945d233d76ff50e22e327296332",
    "experiment_011_statistical_analysis_original.sha256":
        "ec953617bbb9be58b294e8469bfc95c7dbed318bf442ef7e33c55607e44029b9"
}

initial_inventory = {root / name for name in pins}

require(
    set(root.glob("experiment_011*")) == initial_inventory,
    "Unexpected Experiment 011 inventory"
)

print("\n=== EXPERIMENT 011 EVIDENCE PREFLIGHT ===")

for name, expected in pins.items():

    path = root / name
    data = path.read_bytes()

    require(
        digest(data) == expected,
        "Fingerprint mismatch: " + name
    )

    require(path not in protected, "Historical inventory overlap")

    protected[path] = data

    print("FINGERPRINT PASS:", name)

for path in initial_inventory:

    if path.suffix not in {".json", ".py"}:
        continue

    sidecar = path.with_suffix(".sha256")

    require(
        protected[sidecar].decode("utf-8").split() ==
        [digest(protected[path]), path.name],
        "Sidecar mismatch: " + path.name
    )

    print("SIDECAR CONTENT PASS:", sidecar.name)

require(len(protected) == 155, "Protected inventory mismatch")

source_path = root / "experiment_011_statistical_analysis_original.py"
report_path = root / "experiment_011_statistical_report_v010.json"

source = protected[source_path].decode("utf-8")
original_report = json.loads(protected[report_path])

require(len(source.splitlines()) == 579, "Source line count mismatch")

require(
    original_report["created_utc"] ==
    "2026-12-22T21:24:44.043562+00:00",
    "Original report timestamp mismatch"
)

input_pins = original_report["input_sha256"]

require(len(input_pins) == 13, "Analysis input count mismatch")

print("\n=== ORIGINAL ANALYSIS INPUT VERIFICATION ===")

for name, expected in input_pins.items():

    path = root / name

    require(path in protected, "Unprotected analysis input")

    require(
        digest(protected[path]) == expected,
        "Analysis input fingerprint mismatch: " + name
    )

    print("ANALYSIS INPUT PASS:", name)

original_tree = ast.parse(source)

guard = 'root.resolve() == (Path.home() / "QNOID").resolve()'

require(
    source.count(guard) == 1,
    "Working-directory safeguard is not unique"
)

print("\n=== ISOLATED REPRODUCTION ===")

with tempfile.TemporaryDirectory(prefix="qnoid-exp011-repro-") as temp:

    isolated = Path(temp).resolve()

    print("ISOLATED DIRECTORY:", isolated)

    for name in input_pins:

        destination = isolated / name

        require(
            destination.resolve().is_relative_to(isolated),
            "Unsafe isolated input path"
        )

        destination.parent.mkdir(parents=True, exist_ok=True)

        with destination.open("xb") as handle:
            handle.write(protected[root / name])

        require(
            digest(destination.read_bytes()) == input_pins[name],
            "Isolated input fingerprint mismatch"
        )

        print("ISOLATED INPUT PASS:", name)

    replacement = (
        "root.resolve() == Path(" +
        repr(str(isolated)) +
        ").resolve()"
    )

    adapted = source.replace(guard, replacement, 1)

    require(
        adapted.replace(replacement, guard, 1) == source,
        "Unexpected source transformation"
    )

    adapted_tree = ast.parse(adapted)

    original_functions = {
        node.name: ast.dump(node)
        for node in original_tree.body
        if isinstance(node, ast.FunctionDef)
    }

    adapted_functions = {
        node.name: ast.dump(node)
        for node in adapted_tree.body
        if isinstance(node, ast.FunctionDef)
    }

    require(
        set(original_functions) ==
        {"require", "digest", "close", "compare"},
        "Unexpected function inventory"
    )

    require(
        original_functions == adapted_functions,
        "Statistical functions changed"
    )

    compile(adapted, "<isolated_analysis>", "exec")

    print("WORKING-DIRECTORY ADAPTATIONS: 1")
    print("STATISTICAL FUNCTIONS UNCHANGED: 4/4")
    print("ADAPTED SOURCE COMPILATION: PASS")
    print("ORIGINAL SOURCE SHA256:", digest(source.encode("utf-8")))
    print("ADAPTED SOURCE SHA256:", digest(adapted.encode("utf-8")))

    result = subprocess.run(
        [sys.executable, "-B", "-"],
        input=adapted,
        text=True,
        encoding="utf-8",
        cwd=isolated,
        capture_output=True,
        timeout=120
    )

    print("\n=== COMPLETE ISOLATED ANALYSIS OUTPUT ===")
    print(result.stdout)

    if result.stderr:
        print("SUBPROCESS STDERR:")
        print(result.stderr)

    print("ISOLATED PYTHON EXIT CODE:", result.returncode)

    require(
        result.returncode == 0,
        "Isolated analysis execution failed"
    )

    require(
        "INDEPENDENT STATISTICAL REPRODUCTION: PASS"
        in result.stdout.splitlines(),
        "Missing successful reproduction marker"
    )

    reproduced_path = isolated / report_path.name
    reproduced_sidecar = reproduced_path.with_suffix(".sha256")

    reproduced_data = reproduced_path.read_bytes()

    require(
        reproduced_sidecar.read_text().split() ==
        [digest(reproduced_data), reproduced_path.name],
        "Reproduced report fingerprint mismatch"
    )

    reproduced = json.loads(reproduced_data)

    require(
        set(reproduced) == set(original_report),
        "Report field inventory mismatch"
    )

    require(
        reproduced["numpy_version"] ==
        original_report["numpy_version"] ==
        "2.5.5",
        "NumPy version mismatch"
    )

    require(
        reproduced["scipy_version"] ==
        original_report["scipy_version"] ==
        "1.18.1",
        "SciPy version mismatch"
    )

    require(
        reproduced["summary"]["measurements"] == 16000,
        "Reproduced measurement count mismatch"
    )

    require(
        reproduced["summary"]["circuits"] == 16,
        "Reproduced circuit count mismatch"
    )

    require(
        reproduced["summary"]["groups_verified"] == 8,
        "Reproduced group count mismatch"
    )

    require(
        reproduced["summary"]["numerical_cross_checks"] == 16,
        "Reproduced cross-check count mismatch"
    )

    require(
        reproduced["summary"]["statistically_supported_comparisons"] == 2,
        "Reproduced statistical decisions mismatch"
    )

    print("\n=== EXACT REPORT FIELD COMPARISON ===")

    matched_fields = 0

    for field in sorted(original_report):

        if field == "created_utc":
            continue

        require(
            reproduced[field] == original_report[field],
            "Reproduced field mismatch: " + field
        )

        matched_fields += 1

        print("EXACT FIELD MATCH:", field)

    require(
        matched_fields == len(original_report) - 1,
        "Incomplete report comparison"
    )

    print("ORIGINAL REPORT CREATED UTC:",
          original_report["created_utc"])

    print("REPRODUCED REPORT CREATED UTC:",
          reproduced["created_utc"])

    print("REPRODUCED RAW REPORT SHA256:",
          digest(reproduced_data))

    normalized = dict(reproduced)
    normalized["created_utc"] = original_report["created_utc"]

    normalized_data = (
        json.dumps(
            normalized,
            indent=2,
            sort_keys=True,
            ensure_ascii=True,
            allow_nan=False
        ) + "\n"
    ).encode("utf-8")

    require(
        normalized_data == protected[report_path],
        "Timestamp-normalized report bytes differ"
    )

    require(
        digest(normalized_data) == pins[report_path.name],
        "Timestamp-normalized report fingerprint mismatch"
    )

    print("EXACT NON-TIMESTAMP FIELDS:", matched_fields)
    print("TIMESTAMP-NORMALIZED REPORT BYTE MATCH: PASS")
    print("TIMESTAMP-NORMALIZED REPORT SHA256:",
          digest(normalized_data))

    expected_isolated_files = set(input_pins).union({
        reproduced_path.name,
        reproduced_sidecar.name
    })

    actual_isolated_files = {
        path.relative_to(isolated).as_posix()
        for path in isolated.rglob("*")
        if path.is_file()
    }

    require(
        actual_isolated_files == expected_isolated_files,
        "Unexpected isolated file inventory"
    )

    for name in input_pins:

        require(
            (isolated / name).read_bytes() == protected[root / name],
            "Isolated input changed: " + name
        )

        print("ISOLATED INPUT UNCHANGED:", name)

    print("ISOLATED INPUTS UNCHANGED: 13/13")
    print("ISOLATED OUTPUT FILES: 2")

require(not isolated.exists(), "Temporary directory was not removed")

print("\n=== FINAL PROTECTED FILE CHECKS ===")

for path, original_data in protected.items():

    require(
        path.read_bytes() == original_data,
        "Protected file changed: " + path.name
    )

    print("UNCHANGED PASS:", path.relative_to(root).as_posix())

require(
    archive.read_bytes() == archive_data,
    "Trusted archive changed"
)

require(
    set(root.glob("experiment_011*")) == initial_inventory,
    "Original Experiment 011 inventory changed"
)

print("\n=== STEP 142D.4 FINAL SUMMARY ===")
print("HISTORICAL REPOSITORY FILES VERIFIED: 143/143")
print("EXPERIMENT 011 EVIDENCE FILES VERIFIED: 12/12")
print("TRUSTED ANALYSIS INPUTS: 13/13")
print("STATISTICAL FUNCTIONS UNCHANGED: 4/4")
print("WORKING-DIRECTORY ADAPTATIONS: 1")
print("ISOLATED ANALYSIS EXIT CODE: 0")
print("RAW MEASUREMENTS REPRODUCED: 16000")
print("GROUP SCORES REPRODUCED: 8/8")
print("NUMERICAL CROSS-CHECKS: 16/16")
print("STATISTICAL DECISIONS REPRODUCED: 2/2")
print("EXACT NON-TIMESTAMP REPORT FIELDS:", matched_fields)
print("TIMESTAMP-NORMALIZED REPORT BYTE MATCH: PASS")
print("TIMESTAMP-NORMALIZED REPORT FINGERPRINT: PASS")
print("PROTECTED FILES UNCHANGED: 155/155")
print("ORIGINAL ANALYSIS SOURCE UNCHANGED: True")
print("ORIGINAL STATISTICAL REPORT UNCHANGED: True")
print("TRUSTED ARCHIVE UNCHANGED: True")
print("TEMPORARY DIRECTORY REMOVED: True")
print("NEW PERMANENT FILES CREATED: 0")
print("NEW HARDWARE JOBS SUBMITTED: 0")
print("STANDALONE REPRODUCIBILITY TEST: PASS")