import hashlib
import math
import importlib
import zipfile
from pathlib import Path
from collections import Counter

from qiskit.providers.fake_provider import GenericBackendV2
from qiskit.transpiler.preset_passmanagers import (
    generate_preset_pass_manager
)
from qiskit.quantum_info import Statevector

print("=== STEP 143A.3E.10B - DIRECT CORE REGRESSION ===")

def require(condition, message):
    if not condition:
        raise RuntimeError(message)

def digest(data):
    return hashlib.sha256(data).hexdigest()

root = Path.cwd().resolve()
archive = Path.home() / "Downloads" / "QNOID-main (20).zip"

archive_pin = "dd2c2b20fddce8cd45ee07b6fba1d9eabfd950b358d7b94cabfac3db757dd35e"

core_pin = "cf1aadc5c15de369924a6521411b7b024a4c262d02f604ccdedcf9868097d62b"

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

names = [
    "tests/test_ghz_methodology_original.py",
    "tests/test_three_qubit_ranking_original.py",
    "tests/test_ghz_statistics_original.py",
    "tests/test_ghz_statistics_corrected.py",
    "tests/test_native_optimisation_original.py",
    "tests/test_preparation_consistency_extension.py",
    "tests/test_preparation_consistency_combined.py",
    "tests/test_ghz_boundary_statistics_original.py",
    "smartselect_v040_foundation.py",
    "tests/test_compressed_circuit_original.py",
    "tests/test_native_preparation_diagnostics.py",
    "tests/test_compressed_circuit_corrected.py",
    "tests/test_raw_measurement_original.py",
    "tests/test_circuit_safeguards_original.py",
    "tests/test_pauli_observables_original.py",
    "tests/test_pauli_observables_corrected.py",
    "smartselect_v040_core.py"
]

print()
print("=== PRESERVED SOURCE PREFLIGHT ===")

for name in names:
    path = root / name
    sidecar = path.with_suffix(".sha256")

    data = path.read_bytes()
    sidecar_data = sidecar.read_bytes()

    expected = digest(data)

    require(
        sidecar_data ==
        f"{expected}  {path.name}\n".encode("ascii"),
        f"Source and sidecar mismatch: {name}"
    )

    require(path not in protected,
            "Source overlap")

    require(sidecar not in protected,
            "Sidecar overlap")

    protected[path] = expected
    protected[sidecar] = digest(sidecar_data)

    print("SOURCE AND SIDECAR PASS:", name)

require(len(protected) == 193,
        "Protected inventory mismatch")

core_path = root / "smartselect_v040_core.py"

require(digest(core_path.read_bytes()) == core_pin,
        "Permanent core fingerprint mismatch")

ss = importlib.import_module("smartselect_v040_core")

require(Path(ss.__file__).resolve() == core_path,
        "Unexpected imported module location")

print("Permanent module import: PASS")
print("Permanent module fingerprint: MATCH")

checks = 0

def check(condition, label):
    global checks

    require(condition, label)

    checks += 1
    print(f"PASS {checks:03d}: {label}")

def rejected(function, expected, label):
    try:
        function()
    except (RuntimeError, ValueError) as error:
        check(str(error) == expected, label)
    else:
        raise RuntimeError(
            f"Invalid input accepted: {label}"
        )

try:
    print()
    print("=== CONFIGURATION AND GHZ REGRESSION ===")

    check(ss.VERSION == "0.4.0",
          "Version")

    check(ss.SETTINGS ==
          ("ZZZ", "XXX", "XYY", "YXY", "YYX"),
          "Measurement settings")

    check(ss.FAMILY_SIZE == 45,
          "Statistical family size")

    check(math.isclose(ss.LOCAL_ALPHA, 0.05/45),
          "Bonferroni allocation")

    state = Statevector.from_instruction(ss.ghz())

    expected_state = Statevector(
        [1/math.sqrt(2), 0, 0, 0,
         0, 0, 0, 1/math.sqrt(2)]
    )

    check(state.equiv(expected_state),
          "Ideal GHZ state")

    for setting in ss.SETTINGS:
        circuit = ss.measured_ghz(setting)

        check(
            circuit.num_qubits == 3
            and circuit.num_clbits == 3
            and circuit.count_ops().get("measure") == 3
            and circuit.count_ops().get("barrier") == 1,
            f"{setting} circuit structure"
        )

    print()
    print("=== CALIBRATION RANKING REGRESSION ===")

    readout = {
        q: 0.001 * (q + 1)
        for q in range(12)
    }

    edges = {
        (q, q+1): 0.002 * (q + 1)
        for q in range(11)
    }

    ranks = ss.rank_chains(readout, edges)

    check(len(ranks) == 10,
          "Eligible chain inventory")

    check(ranks[0]["chain"] == [0, 1, 2],
          "Best chain")

    check(ranks[-1]["chain"] == [9, 10, 11],
          "Worst chain")

    check(
        math.isclose(ranks[0]["score"], 0.012,
                     abs_tol=1e-12),
        "Best chain score"
    )

    check(
        ss.normalise_edges({
            (0, 1): 0.03,
            (1, 0): 0.01,
            (2, 2): 0.001
        }) == {(0, 1): 0.01},
        "Directional edge normalisation"
    )

    excluded = {
        tuple(ranks[0]["chain"]),
        tuple(ranks[-1]["chain"])
    }

    random_a = ss.select_random_chains(
        ranks, excluded, 5, 5012
    )

    random_b = ss.select_random_chains(
        ranks, excluded, 5, 5012
    )

    check(random_a == random_b,
          "Seeded random reproducibility")

    selected = {
        tuple(row["chain"]) for row in random_a
    }

    check(len(selected) == 5,
          "Five distinct random chains")

    check(not selected.intersection(excluded),
          "Random exclusions")

    rejected(
        lambda: ss.select_random_chains(
            ranks, excluded, 9, 5012
        ),
        "Insufficient eligible chains",
        "Insufficient random candidates rejected"
    )

    print()
    print("=== RAW MEASUREMENT REGRESSION ===")

    favourable_outcomes = {
        "ZZZ": {"000", "111"},
        "XXX": {"000", "011", "101", "110"},
        "XYY": {"001", "010", "100", "111"},
        "YXY": {"001", "010", "100", "111"},
        "YYX": {"001", "010", "100", "111"}
    }

    ideal_counts = {}

    for setting in ss.SETTINGS:
        expected = favourable_outcomes[setting]

        for outcome in ss.OUTCOMES:
            check(
                ss.favourable(setting, outcome) ==
                (outcome in expected),
                f"{setting} outcome {outcome}"
            )

        raw = [
            outcome
            for outcome in sorted(expected)
            for _ in range(1000 // len(expected))
        ]

        result = ss.extract_measurement(
            setting,
            dict(Counter(raw)),
            raw,
            1000
        )

        check(result["successes"] == 1000,
              f"{setting} ideal success count")

        check(len(result["counts"]) == 8,
              f"{setting} normalised outcome inventory")

        check(result["success_probability"] == 1.0,
              f"{setting} ideal success probability")

        ideal_counts[setting] = (
            result["successes"], result["shots"]
        )

    rejected(
        lambda: ss.validate_measurement(
            {"000": 2}, ["000", "111"], 2
        ),
        "Counts and raw bitstrings disagree",
        "Inconsistent raw measurements rejected"
    )

    rejected(
        lambda: ss.validate_measurement(
            {"000": 2}, ["000", "00X"], 2
        ),
        "Invalid raw bitstring",
        "Invalid bitstring rejected"
    )

    rejected(
        lambda: ss.validate_measurement(
            {"000": 2}, ["000", "000"], True
        ),
        "Invalid shot count",
        "Boolean shot count rejected"
    )

    print()
    print("=== STATISTICAL REGRESSION ===")

    ideal = ss.analyse(ideal_counts)

    uniform = ss.analyse({
        "ZZZ": (250, 1000),
        "XXX": (500, 1000),
        "XYY": (500, 1000),
        "YXY": (500, 1000),
        "YYX": (500, 1000)
    })

    check(ideal["fidelity"] == 1.0,
          "Ideal GHZ fidelity")

    check(ideal["entanglement"] is True,
          "Ideal entanglement witness")

    check(math.isclose(uniform["fidelity"], 0.125),
          "Uniform-state fidelity")

    check(uniform["entanglement"] is False,
          "Uniform-state witness")

    lower_zero, upper_zero = ss.interval(0, 1000)
    lower_full, upper_full = ss.interval(1000, 1000)

    check(lower_zero == 0.0 and upper_zero > 0,
          "Zero-success interval")

    check(upper_full == 1.0 and lower_full < 1,
          "Full-success interval")

    check(ss.compare(ideal, uniform)["positive"],
          "Positive fidelity comparison")

    check(ss.compare(uniform, ideal)["negative"],
          "Negative fidelity comparison")

    check(not ss.compare(ideal, ideal)["positive"],
          "Identical comparison not significant")

    mean = ss.random_mean([uniform] * 5)

    check(math.isclose(mean["fidelity"], 0.125),
          "Five-control random mean")

    print()
    print("=== SYNTHETIC PROCESSOR REGRESSION ===")

    coupling = []

    for q in range(19):
        coupling.extend([[q, q+1], [q+1, q]])

    backend = GenericBackendV2(
        num_qubits=20,
        basis_gates=["id", "rz", "sx", "x", "cz"],
        coupling_map=coupling,
        seed=5012
    )

    strategies = [
        ("fixed_forward", 1, [7, 8, 9]),
        ("fixed_reverse", 1, [9, 8, 7]),
        ("default_auto", 1, None),
        ("native_auto", 3, None)
    ]

    validated_circuits = 0
    validated_observables = 0

    for label, level, layout in strategies:
        if layout is None:
            discovery = generate_preset_pass_manager(
                backend=backend,
                optimization_level=level,
                seed_transpiler=7
            ).run(ss.measured_ghz("ZZZ"))

            layout = ss.initial_mapping(discovery)

        print("STRATEGY:", label, "LAYOUT:", layout)

        reference_signature = None

        for setting in ss.SETTINGS:
            manager = generate_preset_pass_manager(
                backend=backend,
                optimization_level=level,
                seed_transpiler=7,
                initial_layout=layout
            )

            compiled = manager.run(
                ss.measured_ghz(setting)
            )

            result = ss.validate_measurement_observables(
                compiled,
                backend.target,
                layout,
                setting
            )

            check(
                result["preparation_state_verified"]
                and result["measurement_locality_verified"]
                and result["measurement_observables_verified"],
                f"{label} {setting} scientific safeguards"
            )

            records = result["measurement_observables"]

            check(
                len(records) == 3
                and all(
                    record["logical_qubit"] == i
                    and record["physical_qubit"] == layout[i]
                    and record["basis"] == setting[::-1][i]
                    and record["maximum_matrix_error"] <= 1e-10
                    for i, record in enumerate(records)
                ),
                f"{label} {setting} observable inventory"
            )

            signature = result["preparation"]

            if reference_signature is None:
                reference_signature = signature

            check(
                ss.signatures_match(
                    reference_signature, signature
                ),
                f"{label} {setting} preparation consistency"
            )

            validated_circuits += 1
            validated_observables += len(records)

    require(validated_circuits == 20,
            "Compiled circuit inventory mismatch")

    require(validated_observables == 60,
            "Observable inventory mismatch")

    require(checks == 147,
            f"Regression check inventory mismatch: {checks}")

finally:
    print()
    print("=== FINAL PROTECTED FILE INTEGRITY ===")

    for path, expected in protected.items():
        require(digest(path.read_bytes()) == expected,
                f"Protected file changed: {path}")

        print("UNCHANGED:",
              path.relative_to(root).as_posix())

    require(digest(archive.read_bytes()) == archive_pin,
            "Historical archive changed")

    print("Protected files unchanged: 193/193")
    print("Historical archive unchanged: PASS")

print()
print("=== STEP 143A.3E.10B FINAL SUMMARY ===")
print("Permanent scientific core fingerprint: MATCH")
print("Direct permanent module regression: PASS")
print("Regression checks:", f"{checks}/147")
print("Compilation strategies: 4/4")
print("Compiled circuits validated: 20/20")
print("Individual observables validated: 60/60")
print("Protected files unchanged: 193/193")
print("Historical archive unchanged: PASS")
print("Files intentionally created: 0")
print("Hardware jobs submitted: 0")
print("DIRECT CORE REGRESSION: PASS")
