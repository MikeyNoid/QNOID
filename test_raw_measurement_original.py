import hashlib
import math
import zipfile
from collections import Counter
from pathlib import Path
import smartselect_v040_foundation as ss

print("=== STEP 143A.3D - RAW MEASUREMENT VALIDATION ===")

def require(condition, message):
    if not condition:
        raise RuntimeError(message)

def digest(data):
    return hashlib.sha256(data).hexdigest()

root = Path.cwd().resolve()
archive = Path.home() / "Downloads" / "QNOID-main (20).zip"

archive_pin = "dd2c2b20fddce8cd45ee07b6fba1d9eabfd950b358d7b94cabfac3db757dd35e"

require(root == (Path.home() / "QNOID").resolve(),
        "Unexpected repository location")

require(digest(archive.read_bytes()) == archive_pin,
        "Historical archive mismatch")

protected = {}

print()
print("=== HISTORICAL PREFLIGHT ===")

with zipfile.ZipFile(archive) as z:
    for entry in z.infolist():
        if entry.is_dir():
            continue

        relative = Path(*Path(entry.filename).parts[1:])
        path = (root / relative).resolve()

        require(path.is_relative_to(root),
                "Unsafe historical path")

        require(path not in protected,
                "Duplicate historical path")

        expected = digest(z.read(entry))

        require(digest(path.read_bytes()) == expected,
                f"Historical mismatch: {relative}")

        protected[path] = expected

        print("PREFLIGHT PASS:", relative.as_posix())

require(len(protected) == 159,
        "Historical inventory mismatch")

pins = {
    "tests/test_ghz_methodology_original.py":
        "79a1f633f9db9582e8b07173e817772c62394b9925f8c2d0b4228054ed9d5813",
    "tests/test_three_qubit_ranking_original.py":
        "5447d15dba0f82b63ca91886e22a3b49633910fb711136611312ffb11929b586",
    "tests/test_ghz_statistics_original.py":
        "011cd9b6efc342e2f6247edb5e774b46a55fe376ab2da5e616fcb5e026dfe875",
    "tests/test_ghz_statistics_corrected.py":
        "404c501fd3ea198b22b78c9218fda4f0c60f0ad59d610c42555e3bd9820d5c18",
    "tests/test_native_optimisation_original.py":
        "62849fe3b71bfda37e9449f6560b3dcd3cc62ec0bd2ec82da63d6dcc326a2a87",
    "tests/test_preparation_consistency_extension.py":
        "bf3db0ad6c50bb3c1e56e35304280b621b6a0fb983a93591600b5a88c5b9bfd3",
    "tests/test_preparation_consistency_combined.py":
        "88266c593794632096d6f105ffb4d3755a8e280af5aa5867d9a362f986e1878f",
    "tests/test_ghz_boundary_statistics_original.py":
        "153673f8fef462515d6e90e80e74a8d4a1e7e995bc64af6b16eceb23e2b7ff47",
    "smartselect_v040_foundation.py":
        "72e372c4a593f358040861b95ff8036efc4f90a16418a08e73dcf5609fd1728d",
    "tests/test_compressed_circuit_original.py":
        "cccc924e665ab12c76e00644fb25bb6a13017cd4f8e2ede4f2cace2c737fb660",
    "tests/test_native_preparation_diagnostics.py":
        "591eb68025df975d89366247b78485baa3238e33b09695661e687e560758ed14",
    "tests/test_compressed_circuit_corrected.py":
        "692d2938b0c49e6670847b41b57a983f57abde724a162593c8ef76e4be61d026"
}

print()
print("=== PRESERVED SOURCE PREFLIGHT ===")

for name, expected in pins.items():
    path = root / name
    sidecar = path.with_suffix(".sha256")

    data = path.read_bytes()
    sidecar_data = sidecar.read_bytes()

    require(digest(data) == expected,
            f"Source fingerprint mismatch: {name}")

    require(
        sidecar_data ==
        f"{expected}  {path.name}\n".encode("ascii"),
        f"Sidecar mismatch: {name}"
    )

    require(path not in protected, "Source overlap")
    require(sidecar not in protected, "Sidecar overlap")

    protected[path] = expected
    protected[sidecar] = digest(sidecar_data)

    print("SOURCE AND SIDECAR PASS:", name)

require(len(protected) == 183,
        "Protected inventory mismatch")

SETTINGS = ("ZZZ", "XXX", "XYY", "YXY", "YYX")
OUTCOMES = tuple(format(i, "03b") for i in range(8))

def valid_bitstring(value):
    return (
        isinstance(value, str)
        and len(value) == 3
        and all(bit in "01" for bit in value)
    )

def validate_measurement(counts, bitstrings, shots):
    require(type(shots) is int and shots >= 2,
            "Invalid shot count")

    require(isinstance(counts, dict),
            "Counts must be a dictionary")

    require(isinstance(bitstrings, list),
            "Bitstrings must be a list")

    require(len(bitstrings) == shots,
            "Raw shot count mismatch")

    for bitstring in bitstrings:
        require(valid_bitstring(bitstring),
                "Invalid raw bitstring")

    for outcome, count in counts.items():
        require(valid_bitstring(outcome),
                "Invalid count outcome")

        require(type(count) is int and count >= 0,
                "Invalid outcome count")

    require(sum(counts.values()) == shots,
            "Reported shot count mismatch")

    reconstructed = Counter(bitstrings)

    normalised = {
        outcome: counts.get(outcome, 0)
        for outcome in OUTCOMES
    }

    require(
        normalised == {
            outcome: reconstructed.get(outcome, 0)
            for outcome in OUTCOMES
        },
        "Counts and raw bitstrings disagree"
    )

    return normalised

def favourable(setting, outcome):
    require(setting in SETTINGS,
            "Invalid measurement setting")

    require(valid_bitstring(outcome),
            "Invalid measurement outcome")

    if setting == "ZZZ":
        return outcome in ("000", "111")

    parity = outcome.count("1") % 2

    if setting == "XXX":
        return parity == 0

    return parity == 1

def extract_measurement(setting, counts, bitstrings, shots):
    require(setting in SETTINGS,
            "Invalid measurement setting")

    normalised = validate_measurement(
        counts, bitstrings, shots
    )

    successes = sum(
        count
        for outcome, count in normalised.items()
        if favourable(setting, outcome)
    )

    raw_successes = sum(
        favourable(setting, outcome)
        for outcome in bitstrings
    )

    require(successes == raw_successes,
            "Favourable outcome mismatch")

    return {
        "setting": setting,
        "shots": shots,
        "counts": normalised,
        "bitstrings": list(bitstrings),
        "successes": successes,
        "success_probability": successes / shots
    }

passed = 0

def check(condition, name):
    global passed

    require(condition, name)

    passed += 1
    print(f"PASS {passed:02d}: {name}")

def rejected(function, name):
    try:
        function()
    except RuntimeError:
        check(True, name)
    else:
        raise RuntimeError(
            f"Invalid input accepted: {name}"
        )

try:
    print()
    print("=== OUTCOME CLASSIFICATION ===")

    expected = {
        "ZZZ": {"000", "111"},
        "XXX": {"000", "011", "101", "110"},
        "XYY": {"001", "010", "100", "111"},
        "YXY": {"001", "010", "100", "111"},
        "YYX": {"001", "010", "100", "111"}
    }

    for setting in SETTINGS:
        for outcome in OUTCOMES:
            check(
                favourable(setting, outcome)
                == (outcome in expected[setting]),
                f"{setting} outcome {outcome}"
            )

    print()
    print("=== SYNTHETIC MEASUREMENT EXTRACTION ===")

    ideal = {}
    uniform = {}
    opposite = {}

    for setting in SETTINGS:
        good = sorted(expected[setting])
        bad = sorted(set(OUTCOMES) - expected[setting])

        raw = good * (1000 // len(good))

        result = extract_measurement(
            setting, dict(Counter(raw)), raw, 1000
        )

        ideal[setting] = (result["successes"], 1000)

        check(
            result["successes"] == 1000,
            f"{setting}: perfect favourable outcomes"
        )

        raw = list(OUTCOMES) * 125

        result = extract_measurement(
            setting, dict(Counter(raw)), raw, 1000
        )

        expected_count = 250 if setting == "ZZZ" else 500

        uniform[setting] = (
            result["successes"], 1000
        )

        check(
            result["successes"] == expected_count,
            f"{setting}: uniform outcomes"
        )

        raw = good * (1000 // len(good)) if setting == "ZZZ" else bad * (1000 // len(bad))

        result = extract_measurement(
            setting, dict(Counter(raw)), raw, 1000
        )

        opposite[setting] = (
            result["successes"], 1000
        )

        check(
            result["successes"] ==
            (1000 if setting == "ZZZ" else 0),
            f"{setting}: opposite-phase outcomes"
        )

    print()
    print("=== FIDELITY INTEGRATION ===")

    for label, data, expected_value in [
        ("Ideal GHZ", ideal, 1.0),
        ("Uniform outcomes", uniform, 0.125),
        ("Opposite-phase GHZ", opposite, 0.0)
    ]:
        analysis = ss.analyse(data)

        print(label, analysis)

        check(
            math.isclose(
                analysis["fidelity"],
                expected_value,
                rel_tol=0,
                abs_tol=1e-12
            ),
            f"{label}: correct fidelity"
        )

    print()
    print("=== SPARSE COUNT HANDLING ===")

    raw = ["000", "111"]

    sparse = validate_measurement(
        {"000": 1, "111": 1}, raw, 2
    )

    check(len(sparse) == 8,
          "All eight outcomes retained")

    check(sparse["001"] == 0,
          "Absent outcomes normalised to zero")

    check(
        validate_measurement(sparse, raw, 2) == sparse,
        "Explicit zero counts accepted"
    )

    print()
    print("=== ADVERSARIAL REJECTION TESTS ===")

    cases = [
        ("Boolean shots",
         lambda: validate_measurement({"000": 2}, ["000"] * 2, True)),
        ("Too few shots",
         lambda: validate_measurement({"000": 1}, ["000"], 1)),
        ("Floating-point shots",
         lambda: validate_measurement({"000": 2}, ["000"] * 2, 2.0)),
        ("Incorrect raw length",
         lambda: validate_measurement({"000": 2}, ["000"], 2)),
        ("Incorrect count total",
         lambda: validate_measurement({"000": 1}, ["000"] * 2, 2)),
        ("Raw/count disagreement",
         lambda: validate_measurement({"111": 2}, ["000"] * 2, 2)),
        ("Invalid raw character",
         lambda: validate_measurement({"000": 2}, ["000", "002"], 2)),
        ("Invalid raw width",
         lambda: validate_measurement({"000": 2}, ["00", "000"], 2)),
        ("Non-string raw outcome",
         lambda: validate_measurement({"000": 2}, [0, "000"], 2)),
        ("Invalid count key",
         lambda: validate_measurement({"002": 2}, ["000"] * 2, 2)),
        ("Invalid count width",
         lambda: validate_measurement({"0000": 2}, ["000"] * 2, 2)),
        ("Negative count",
         lambda: validate_measurement({"000": 3, "111": -1}, ["000"] * 2, 2)),
        ("Boolean count",
         lambda: validate_measurement({"000": True, "111": 1}, ["000", "111"], 2)),
        ("Floating-point count",
         lambda: validate_measurement({"000": 2.0}, ["000"] * 2, 2)),
        ("Invalid counts container",
         lambda: validate_measurement([2], ["000"] * 2, 2)),
        ("Invalid raw container",
         lambda: validate_measurement({"000": 2}, ("000", "000"), 2)),
        ("Unsupported measurement setting",
         lambda: extract_measurement("XYZ", {"000": 2}, ["000"] * 2, 2)),
        ("Invalid parity input",
         lambda: favourable("XXX", "abc"))
    ]

    for name, function in cases:
        rejected(function, name)

    require(passed == 79,
            f"Unexpected test inventory: {passed}")

finally:
    print()
    print("=== FINAL PROTECTED FILE VERIFICATION ===")

    unchanged = 0

    for path, expected_hash in protected.items():
        require(
            digest(path.read_bytes()) == expected_hash,
            f"Protected file changed: {path}"
        )

        unchanged += 1
        print("UNCHANGED:", path.relative_to(root).as_posix())

    require(unchanged == 183,
            "Final inventory mismatch")

    require(digest(archive.read_bytes()) == archive_pin,
            "Historical archive changed")

    print("Historical archive unchanged: PASS")

print()
print("=== STEP 143A.3D FINAL SUMMARY ===")
print("Historical preflight: 159/159")
print("Preserved sources and sidecars: 24/24")
print("Outcome classifications: 40/40")
print("Synthetic measurement checks: 15/15")
print("Fidelity integration checks: 3/3")
print("Sparse count checks: 3/3")
print("Adversarial rejection tests: 18/18")
print("Total validation checks:", f"{passed}/79")
print("Protected files unchanged: 183/183")
print("Historical archive unchanged: PASS")
print("Files intentionally created: 0")
print("Hardware jobs submitted: 0")
print("RAW MEASUREMENT VALIDATION: PASS")