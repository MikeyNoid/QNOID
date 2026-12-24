import hashlib
import pprint
from pathlib import Path

from qiskit.providers.fake_provider import GenericBackendV2
from qiskit.transpiler import generate_preset_pass_manager

print("=== STEP 143A.3C.1 - NATIVE PREPARATION DIAGNOSTICS ===")

root = Path.cwd().resolve()

def require(condition, message):
    if not condition:
        raise RuntimeError(message)

def digest(data):
    return hashlib.sha256(data).hexdigest()

foundation = root / "smartselect_v040_foundation.py"
sidecar = foundation.with_suffix(".sha256")

expected = "72e372c4a593f358040861b95ff8036efc4f90a16418a08e73dcf5609fd1728d"

require(digest(foundation.read_bytes()) == expected,
        "Foundation fingerprint mismatch")

require(
    sidecar.read_bytes() ==
    f"{expected}  {foundation.name}\n".encode("ascii"),
    "Foundation sidecar mismatch"
)

print("Foundation fingerprint: PASS")
print("Foundation sidecar: PASS")

import smartselect_v040_foundation as ss

edges = []

for i in range(19):
    edges.extend([(i, i+1), (i+1, i)])

backend = GenericBackendV2(
    num_qubits=20,
    basis_gates=["id", "rz", "sx", "x", "cz"],
    coupling_map=edges,
    seed=5012,
    noise_info=True
)

def compile_setting(setting, layout=None):
    options = {}

    if layout is not None:
        options["initial_layout"] = layout

    manager = generate_preset_pass_manager(
        backend=backend,
        optimization_level=3,
        seed_transpiler=5012,
        **options
    )

    return manager.run(ss.measured_ghz(setting))

try:
    automatic = compile_setting("ZZZ")
    selected = ss.initial_mapping(automatic)

    print()
    print("=== AUTOMATIC BASELINE ===")
    print("Selected layout:", selected)
    print("Final layout:", ss.final_mapping(automatic))
    print("Measurement mapping:", ss.measurement_mapping(automatic))

    require(selected == [3, 4, 5],
            "Original automatic layout not reproduced")

    records = {}

    def inspect(label, circuit):
        signature = ss.preparation_signature(circuit)

        records[label] = {
            "initial": ss.initial_mapping(circuit),
            "final": ss.final_mapping(circuit),
            "measurement": ss.measurement_mapping(circuit),
            "signature": signature
        }

        print()
        print("=== CIRCUIT:", label, "===")
        print("Initial layout:", records[label]["initial"])
        print("Final layout:", records[label]["final"])
        print("Measurement mapping:", records[label]["measurement"])
        print("Global phase:", float(circuit.global_phase))
        print("Preparation signature:")
        pprint.pprint(signature, width=120, sort_dicts=False)

        print("Complete active instruction sequence:")

        for index, instruction in enumerate(circuit.data):
            operation = instruction.operation

            physical = [
                circuit.find_bit(q).index
                for q in instruction.qubits
            ]

            classical = [
                circuit.find_bit(c).index
                for c in instruction.clbits
            ]

            print(
                index,
                operation.name,
                "qubits=", physical,
                "classical=", classical,
                "params=", list(operation.params)
            )

    inspect("auto_ZZZ", automatic)
    inspect("auto_ZZZ_repeat", compile_setting("ZZZ"))
    inspect("auto_XXX", compile_setting("XXX"))

    for setting in ss.settings:
        inspect(
            f"fixed_{setting}",
            compile_setting(setting, selected)
        )

    inspect(
        "fixed_ZZZ_repeat",
        compile_setting("ZZZ", selected)
    )

    def compare(label_a, label_b):
        a = records[label_a]
        b = records[label_b]

        same_initial = a["initial"] == b["initial"]
        same_final = a["final"] == b["final"]

        same_preparation = ss.signatures_match(
            a["signature"], b["signature"]
        )

        print()
        print("Comparison:", label_a, "vs", label_b)
        print("Same initial layout:", same_initial)
        print("Same final layout:", same_final)
        print("Same preparation:", same_preparation)

        return same_preparation

    print()
    print("=== PREPARATION COMPARISON MATRIX ===")

    auto_repeat = compare(
        "auto_ZZZ", "auto_ZZZ_repeat"
    )

    fixed_repeat = compare(
        "fixed_ZZZ", "fixed_ZZZ_repeat"
    )

    auto_fixed = compare(
        "auto_ZZZ", "fixed_ZZZ"
    )

    auto_basis = compare(
        "auto_ZZZ", "auto_XXX"
    )

    fixed_results = {}

    for setting in ss.settings:
        fixed_results[setting] = compare(
            "fixed_ZZZ", f"fixed_{setting}"
        )

    original_failure = compare(
        "auto_ZZZ", "fixed_XXX"
    )

    require(len(records) == 9,
            "Incomplete diagnostic inventory")

    print()
    print("=== DIAGNOSTIC FINDINGS ===")
    print("Automatic repeat consistent:", auto_repeat)
    print("Fixed repeat consistent:", fixed_repeat)
    print("Automatic vs fixed ZZZ:", auto_fixed)
    print("Automatic ZZZ vs automatic XXX:", auto_basis)

    print(
        "Fixed-layout settings consistent:",
        f"{sum(fixed_results.values())}/5"
    )

    print("Fixed-layout results:", fixed_results)
    print("Original mismatch reproduced:", not original_failure)

finally:
    require(digest(foundation.read_bytes()) == expected,
            "Foundation changed")

    require(
        sidecar.read_bytes() ==
        f"{expected}  {foundation.name}\n".encode("ascii"),
        "Foundation sidecar changed"
    )

    print()
    print("Foundation unchanged: PASS")
    print("Foundation sidecar unchanged: PASS")

print()
print("=== STEP 143A.3C.1 FINAL SUMMARY ===")
print("Diagnostic circuits inspected:", f"{len(records)}/9")
print("Automatic compilation repeat tested: PASS")
print("Fixed compilation repeat tested: PASS")
print("Automatic versus fixed compilation tested: PASS")
print("Measurement-setting consistency investigated: PASS")
print("Files created: 0")
print("Files modified: 0")
print("Hardware jobs submitted: 0")
print("NATIVE PREPARATION DIAGNOSTICS: COMPLETE")