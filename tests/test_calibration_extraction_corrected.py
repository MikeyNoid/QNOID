import hashlib
import json
import math
import zipfile
from pathlib import Path
from types import SimpleNamespace

from qiskit.providers.fake_provider import GenericBackendV2

print("=== STEP 143A.3F.3B - CALIBRATION EXTRACTION VALIDATION ===")

def require(condition, message):
    if not condition:
        raise RuntimeError(message)

def digest(data):
    return hashlib.sha256(data).hexdigest()

root = Path.cwd().resolve()
archive = Path.home() / "Downloads" / "QNOID-main (20).zip"

archive_pin = "dd2c2b20fddce8cd45ee07b6fba1d9eabfd950b358d7b94cabfac3db757dd35e"
core_pin = "cf1aadc5c15de369924a6521411b7b024a4c262d02f604ccdedcf9868097d62b"
group_pin = "70446e9cfb25881ffbc193b70863ef6eb46fe31ce13889ca631fc916daa3aaad"

require(
    root == (Path.home() / "QNOID").resolve(),
    "Unexpected repository location"
)

require(
    digest(archive.read_bytes()) == archive_pin,
    "Historical archive mismatch"
)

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

        fingerprint = digest(z.read(entry))

        require(
            digest(path.read_bytes()) == fingerprint,
            f"Historical mismatch: {relative}"
        )

        protected[path] = fingerprint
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
    "smartselect_v040_core.py",
    "tests/test_permanent_core_regression_original.py",
    "tests/test_group_selection_original.py"
]

print()
print("=== PRESERVED SOURCE PREFLIGHT ===")

for name in names:
    path = root / name
    sidecar = path.with_suffix(".sha256")

    for item in (path, sidecar):
        require(not item.is_symlink(),
                f"Unexpected symlink: {item}")

        require(item.resolve().is_relative_to(root),
                f"Unsafe source path: {item}")

        require(item not in protected,
                f"Protected path overlap: {item}")

    fingerprint = digest(path.read_bytes())
    sidecar_data = sidecar.read_bytes()

    require(
        sidecar_data ==
        f"{fingerprint}  {path.name}\n".encode("ascii"),
        f"Sidecar mismatch: {name}"
    )

    protected[path] = fingerprint
    protected[sidecar] = digest(sidecar_data)

    print("SOURCE AND SIDECAR PASS:", name)

require(len(protected) == 197,
        "Protected inventory mismatch")

require(
    digest((root / "smartselect_v040_core.py").read_bytes())
    == core_pin,
    "Permanent core mismatch"
)

require(
    digest((root / "tests/test_group_selection_original.py").read_bytes())
    == group_pin,
    "Group selection source mismatch"
)

import smartselect_v040_core as ss

require(
    Path(ss.__file__).resolve()
    == root / "smartselect_v040_core.py",
    "Unexpected scientific core import"
)

def valid_physical_index(value, width):
    return (
        type(value) is int
        and 0 <= value < width
    )

def calibration_fingerprint(snapshot):
    encoded = json.dumps(
        snapshot,
        sort_keys=True,
        separators=(",", ":"),
        ensure_ascii=True,
        allow_nan=False
    ).encode("utf-8")

    return digest(encoded)

def extract_calibrations(target):
    width = target.num_qubits

    require(
        type(width) is int and width >= 3,
        "Invalid target width"
    )

    require(
        "measure" in target.operation_names,
        "Measurement instruction unavailable"
    )

    require(
        "cz" in target.operation_names,
        "CZ instruction unavailable"
    )

    readout = {}
    directional = {}
    excluded = []

    for operation, arity in (
        ("measure", 1),
        ("cz", 2)
    ):
        for qargs, properties in target[operation].items():

            reason = None

            if not isinstance(qargs, tuple):
                reason = "invalid_qargs"

            elif len(qargs) != arity:
                reason = "invalid_arity"

            elif not all(
                valid_physical_index(q, width)
                for q in qargs
            ):
                reason = "invalid_physical_index"

            elif len(set(qargs)) != arity:
                reason = "duplicate_physical_index"

            elif properties is None:
                reason = "missing_properties"

            elif not hasattr(properties, "error"):
                reason = "missing_error_attribute"

            elif not ss.valid_error(properties.error):
                reason = "invalid_error"

            if reason is not None:
                excluded.append({
                    "operation": operation,
                    "qargs": repr(qargs),
                    "reason": reason
                })
                continue

            error = float(properties.error)

            if error == 0:
                error = 0.0

            if operation == "measure":
                readout[qargs[0]] = error
            else:
                directional[qargs] = error

    excluded.sort(
        key=lambda row: (
            row["operation"],
            row["qargs"],
            row["reason"]
        )
    )

    snapshot = {
        "schema": "qnoid_calibration_v010",
        "num_qubits": width,
        "readout": [
            {"qubit": q, "error": error}
            for q, error in sorted(readout.items())
        ],
        "directional_cz": [
            {"qubits": list(pair), "error": error}
            for pair, error in sorted(directional.items())
        ],
        "excluded": excluded
    }

    return {
        "readout": readout,
        "directional_cz": directional,
        "snapshot": snapshot,
        "sha256": calibration_fingerprint(snapshot)
    }

class SyntheticTarget:
    def __init__(self, width, operations):
        self.num_qubits = width
        self.operations = operations
        self.operation_names = set(operations)

    def __getitem__(self, name):
        return self.operations[name]

def properties(error):
    return SimpleNamespace(error=error)

checks = []

def check(condition, description):
    require(condition, description)
    checks.append(description)
    print(f"PASS {len(checks):02d}: {description}")

def rejected(function, expected, description):
    try:
        function()
    except RuntimeError as error:
        require(
            str(error) == expected,
            f"Unexpected rejection: {error}"
        )
        check(True, description)
    else:
        raise RuntimeError(
            f"Expected rejection missing: {description}"
        )

try:
    print()
    print("=== SYNTHETIC QISKIT BACKEND VALIDATION ===")

    edges = [
        edge
        for i in range(19)
        for edge in ([i, i + 1], [i + 1, i])
    ]

    backend = GenericBackendV2(
        num_qubits=20,
        basis_gates=["id", "rz", "sx", "x", "cz"],
        coupling_map=edges,
        seed=5012,
        noise_info=True
    )

    result = extract_calibrations(backend.target)

    readout = result["readout"]
    directional = result["directional_cz"]
    snapshot = result["snapshot"]

    check(len(readout) == 20,
          "All 20 readout calibrations extracted")

    check(len(directional) == 38,
          "All 38 directional CZ calibrations extracted")

    check(snapshot["excluded"] == [],
          "No valid synthetic entries excluded")

    check(
        set(readout) == set(range(20)),
        "Physical readout inventory correct"
    )

    check(
        set(directional) == {tuple(edge) for edge in edges},
        "Directional connectivity inventory correct"
    )

    check(
        directional[(14, 15)] != directional[(15, 14)],
        "Asymmetric directional errors preserved"
    )

    check(
        all(
            readout[q] == backend.target["measure"][(q,)].error
            for q in readout
        ),
        "Readout values match target exactly"
    )

    check(
        all(
            directional[pair] == backend.target["cz"][pair].error
            for pair in directional
        ),
        "Directional CZ values match target exactly"
    )

    ranks = ss.rank_chains(readout, directional)

    check(len(ranks) == 18,
          "All 18 eligible chains reproduced")

    check(ranks[0]["chain"] == [3, 4, 5],
          "Original best ranked chain reproduced")

    check(ranks[-1]["chain"] == [12, 13, 14],
          "Original worst ranked chain reproduced")

    check(
        math.isclose(
            ranks[0]["score"],
            0.008055524681854878,
            rel_tol=0,
            abs_tol=1e-15
        ),
        "Original best calibration score reproduced"
    )

    check(
        math.isclose(
            ranks[-1]["score"],
            0.015814392778484312,
            rel_tol=0,
            abs_tol=1e-15
        ),
        "Original worst calibration score reproduced"
    )

    check(
        result["sha256"]
        == extract_calibrations(backend.target)["sha256"],
        "Repeated extraction fingerprint identical"
    )

    reversed_operations = {
        name: dict(reversed(
            list(backend.target[name].items())
        ))
        for name in ("measure", "cz")
    }

    reordered = extract_calibrations(
        SyntheticTarget(20, reversed_operations)
    )

    check(
        reordered["snapshot"] == snapshot,
        "Calibration snapshot independent of entry order"
    )

    check(
        reordered["sha256"] == result["sha256"],
        "Calibration fingerprint independent of entry order"
    )

    changed_operations = {
        name: dict(values)
        for name, values in reversed_operations.items()
    }

    changed_operations["cz"][(14, 15)] = properties(0.25)

    changed = extract_calibrations(
        SyntheticTarget(20, changed_operations)
    )

    check(
        changed["sha256"] != result["sha256"],
        "Changed directional calibration changes fingerprint"
    )

    check(
        changed["directional_cz"][(15, 14)]
        == directional[(15, 14)],
        "Opposite directional calibration remains unchanged"
    )

    print()
    print("=== MALFORMED CALIBRATION VALIDATION ===")

    malformed = SyntheticTarget(
        20,
        {
            "measure": {
                (0,): properties(0.0),
                (1,): properties(1.0),
                (2,): properties(float("nan")),
                (3,): properties(float("inf")),
                (4,): properties(-0.01),
                (5,): properties(1.01),
                (6,): properties(True),
                (7,): properties("0.01"),
                (8,): None,
                (9,): SimpleNamespace(),
                (10,): properties(None),
                (-1,): properties(0.01),
                (20,): properties(0.01),
                (True,): properties(0.01),
                (11.5,): properties(0.01),
                (12, 13): properties(0.01),
                None: properties(0.01)
            },
            "cz": {
                (0, 1): properties(0.02),
                (1, 0): properties(0.03),
                (2, 2): properties(0.01),
                (3,): properties(0.01),
                (4, 5, 6): properties(0.01),
                (7, 20): properties(0.01),
                (-1, 8): properties(0.01),
                (9, 10): properties(float("-inf")),
                (11, 12): None,
                (13, 14): properties(False),
                None: properties(0.01)
            }
        }
    )

    # Python considers True and 1 equal dictionary keys.
    # Test boolean indices separately to avoid key collisions.
    malformed.operations["measure"].pop((True,))
    malformed.operations["measure"][(1,)] = properties(1.0)

    bad = extract_calibrations(malformed)

    check(
        bad["readout"] == {0: 0.0, 1: 1.0},
        "Only valid readout boundary values retained"
    )

    check(
        bad["directional_cz"] == {
            (0, 1): 0.02,
            (1, 0): 0.03
        },
        "Only valid directional CZ values retained"
    )

    exclusions = bad["snapshot"]["excluded"]

    check(
        len(exclusions) == 23,
        "All 23 malformed entries explicitly excluded"
    )

    reasons = {
        (row["operation"], row["qargs"]): row["reason"]
        for row in exclusions
    }

    for q in range(2, 8):
        check(
            reasons[("measure", repr((q,)))]
            == "invalid_error",
            f"Invalid readout error rejected at qubit {q}"
        )

    check(
        reasons[("measure", "(8,)")] == "missing_properties",
        "Missing measurement properties rejected"
    )

    check(
        reasons[("measure", "(9,)")] == "missing_error_attribute",
        "Missing error attribute rejected"
    )

    check(
        reasons[("measure", "(10,)")] == "invalid_error",
        "Missing error value rejected"
    )

    check(
        reasons[("measure", "(-1,)")] == "invalid_physical_index",
        "Negative physical index rejected"
    )

    check(
        reasons[("measure", "(20,)")] == "invalid_physical_index",
        "Out-of-range physical index rejected"
    )

    check(
        reasons[("measure", "(11.5,)")] == "invalid_physical_index",
        "Floating-point physical index rejected"
    )

    check(
        reasons[("measure", "(12, 13)")] == "invalid_arity",
        "Incorrect measurement arity rejected"
    )

    check(
        reasons[("measure", "None")] == "invalid_qargs",
        "Global measurement entry rejected"
    )

    check(
        reasons[("cz", "(2, 2)")] == "duplicate_physical_index",
        "Self-connected CZ gate rejected"
    )

    check(
        reasons[("cz", "(3,)")] == "invalid_arity",
        "Single-qubit CZ entry rejected"
    )

    check(
        reasons[("cz", "(4, 5, 6)")] == "invalid_arity",
        "Three-qubit CZ entry rejected"
    )

    check(
        reasons[("cz", "(7, 20)")] == "invalid_physical_index",
        "Out-of-range CZ index rejected"
    )

    check(
        reasons[("cz", "(-1, 8)")] == "invalid_physical_index",
        "Negative CZ index rejected"
    )

    check(
        reasons[("cz", "(9, 10)")] == "invalid_error",
        "Non-finite CZ error rejected"
    )

    check(
        reasons[("cz", "(11, 12)")] == "missing_properties",
        "Missing CZ properties rejected"
    )

    check(
        reasons[("cz", "(13, 14)")] == "invalid_error",
        "Boolean CZ error rejected"
    )

    check(
        reasons[("cz", "None")] == "invalid_qargs",
        "Global CZ entry rejected"
    )

    boolean_target = SyntheticTarget(
        3,
        {
            "measure": {(True,): properties(0.01)},
            "cz": {(False, 2): properties(0.01)}
        }
    )

    boolean_result = extract_calibrations(boolean_target)

    check(
        boolean_result["readout"] == {}
        and boolean_result["directional_cz"] == {},
        "Boolean physical indices rejected"
    )

    check(
        len(boolean_result["snapshot"]["excluded"]) == 2
        and all(
            row["reason"] == "invalid_physical_index"
            for row in boolean_result["snapshot"]["excluded"]
        ),
        "Boolean index rejection reasons verified"
    )

    check(
        ss.rank_chains(
            bad["readout"],
            bad["directional_cz"]
        ) == [],
        "Invalid calibrations cannot create eligible chains"
    )

    check(
        bad["sha256"]
        == extract_calibrations(malformed)["sha256"],
        "Malformed calibration fingerprint reproducible"
    )

    check(
        json.loads(json.dumps(
            bad["snapshot"],
            allow_nan=False
        )) == bad["snapshot"],
        "Excluded calibration snapshot safely serialisable"
    )

    rejected(
        lambda: extract_calibrations(
            SyntheticTarget(2, {"measure": {}, "cz": {}})
        ),
        "Invalid target width",
        "Insufficient target width rejected"
    )

    rejected(
        lambda: extract_calibrations(
            SyntheticTarget(True, {"measure": {}, "cz": {}})
        ),
        "Invalid target width",
        "Boolean target width rejected"
    )

    rejected(
        lambda: extract_calibrations(
            SyntheticTarget(20, {"cz": {}})
        ),
        "Measurement instruction unavailable",
        "Missing measurement instruction rejected"
    )

    rejected(
        lambda: extract_calibrations(
            SyntheticTarget(20, {"measure": {}})
        ),
        "CZ instruction unavailable",
        "Missing CZ instruction rejected"
    )

    print()
    print("=== CALIBRATION EVIDENCE ===")

    print("Synthetic calibration SHA256:", result["sha256"])
    print("Changed calibration SHA256:", changed["sha256"])
    print("Malformed calibration SHA256:", bad["sha256"])

    for row in exclusions:
        print("EXCLUDED:", json.dumps(row, sort_keys=True))

    print("Best ranked chain:", ranks[0])
    print("Worst ranked chain:", ranks[-1])

    require(len(checks) == 53,
            f"Unexpected check inventory: {len(checks)}")

finally:
    print()
    print("=== FINAL PROTECTED FILE INTEGRITY ===")

    for path, fingerprint in protected.items():
        require(
            digest(path.read_bytes()) == fingerprint,
            f"Protected file changed: {path}"
        )

        print("UNCHANGED:",
              path.relative_to(root).as_posix())

    require(
        digest(archive.read_bytes()) == archive_pin,
        "Historical archive changed"
    )

print()
print("=== STEP 143A.3F.3B.1 FINAL SUMMARY ===")
print("Calibration extraction checks:", f"{len(checks)}/53")
print("Synthetic readout calibrations: 20/20")
print("Synthetic directional CZ calibrations: 38/38")
print("Eligible ranked chains: 18/18")
print("Malformed entries excluded:", len(exclusions))
print("Deterministic calibration fingerprints: PASS")
print("Original ranking reproduced: PASS")
print("Protected files unchanged: 197/197")
print("Historical archive unchanged: PASS")
print("Scientific core modifications: 0")
print("Files intentionally created: 0")
print("Hardware jobs submitted: 0")
print("CALIBRATION EXTRACTION VALIDATION: PASS")
