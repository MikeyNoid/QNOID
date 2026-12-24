import hashlib
import math
import sys
from pathlib import Path

from qiskit import QuantumCircuit
from qiskit.quantum_info import Statevector
from qiskit.providers.fake_provider import GenericBackendV2
from qiskit.transpiler import generate_preset_pass_manager

print("=== STEP 143A.3C - COMPRESSED CIRCUIT VALIDATION ===")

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

sys.path.insert(0, str(root))

import smartselect_v040_foundation as ss

def compressed_circuit(circuit, target, selected):
    selected = list(selected)

    require(len(selected) == 3,
            "Expected three physical qubits")

    require(len(set(selected)) == 3,
            "Duplicate physical qubits")

    require(all(type(q) is int and
                0 <= q < circuit.num_qubits
                for q in selected),
            "Invalid physical qubit index")

    require(circuit.num_clbits == 3,
            "Unexpected classical register size")

    require(ss.initial_mapping(circuit) == selected,
            "Initial layout mismatch")

    require(ss.final_mapping(circuit) == selected,
            "Final layout mismatch")

    require(ss.measurement_mapping(circuit) == selected,
            "Measurement mapping mismatch")

    mapping = {
        physical: logical
        for logical, physical in enumerate(selected)
    }

    compressed = QuantumCircuit(3)
    compressed.global_phase = circuit.global_phase

    gates = []
    measured = set()
    barriers = 0

    for instruction in circuit.data:
        operation = instruction.operation
        name = operation.name

        physical = tuple(
            circuit.find_bit(q).index
            for q in instruction.qubits
        )

        if name == "barrier":
            require(not measured,
                    "Barrier after measurement")

            require(set(selected).issubset(physical),
                    "Incomplete preparation barrier")

            barriers += 1
            continue

        require(set(physical).issubset(mapping),
                f"Operation outside selected qubits: {name}")

        require(
            target.instruction_supported(
                operation_name=name,
                qargs=physical
            ),
            f"Unsupported operation: {name} {physical}"
        )

        if name == "measure":
            require(barriers == 1,
                    "Measurement before preparation barrier")

            require(len(physical) == 1,
                    "Unexpected measurement width")

            require(physical[0] not in measured,
                    "Duplicate physical measurement")

            measured.add(physical[0])
            continue

        require(not measured,
                "Quantum operation after measurement")

        require(not instruction.clbits,
                "Unexpected classical operation")

        require(name in {"id", "rz", "sx", "x", "cz"},
                f"Unexpected native gate: {name}")

        require(all(math.isfinite(float(p))
                    for p in operation.params),
                "Invalid gate parameter")

        compressed.append(
            operation,
            [mapping[q] for q in physical]
        )

        gates.append({
            "gate": name,
            "qubits": list(physical),
            "params": [
                float(p) for p in operation.params
            ]
        })

    require(barriers == 1,
            "Unexpected preparation barrier count")

    require(measured == set(selected),
            "Incomplete physical measurements")

    require(len(gates) > 0,
            "Empty native gate sequence")

    return compressed, gates


def probabilities(circuit):
    state = Statevector.from_instruction(circuit)
    raw = state.probabilities_dict()

    return {
        format(i, "03b"): float(
            raw.get(format(i, "03b"), 0.0)
        )
        for i in range(8)
    }


def validate_probabilities(compiled, target,
                           selected, setting):

    compressed, gates = compressed_circuit(
        compiled, target, selected
    )

    reference = ss.measured_ghz(
        setting
    ).remove_final_measurements(inplace=False)

    actual = probabilities(compressed)
    expected = probabilities(reference)

    require(
        math.isclose(
            math.fsum(actual.values()), 1.0,
            rel_tol=0, abs_tol=1e-10
        ),
        "Invalid probability normalisation"
    )

    for bits in expected:
        require(
            math.isclose(
                actual[bits], expected[bits],
                rel_tol=0, abs_tol=1e-10
            ),
            f"Probability mismatch: {setting} {bits}"
        )

    return {
        "setting": setting,
        "layout": list(selected),
        "probabilities": actual,
        "gates": gates,
        "preparation": ss.preparation_signature(compiled)
    }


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

print()
print("Synthetic backend qubits:", backend.num_qubits)
print("Active simulation qubits: 3")

checks = []

def check(condition, name):
    require(condition, name)
    checks.append(name)
    print(f"PASS {len(checks):02d}: {name}")

def compile_setting(setting, level, layout=None):
    options = {}

    if layout is not None:
        options["initial_layout"] = layout

    manager = generate_preset_pass_manager(
        backend=backend,
        optimization_level=level,
        seed_transpiler=5012,
        **options
    )

    return manager.run(ss.measured_ghz(setting))

records = {}

print()
print("=== FIXED AND AUTOMATIC LAYOUT VALIDATION ===")

for label, level, layout in (
    ("fixed_forward", 1, [7, 8, 9]),
    ("fixed_reverse", 1, [9, 8, 7]),
    ("default", 1, None),
    ("native", 3, None)
):
    first = compile_setting("ZZZ", level, layout)
    selected = ss.initial_mapping(first)

    if layout is not None:
        require(selected == layout,
                "Fixed layout not retained")

    print()
    print("Group:", label)
    print("Optimisation level:", level)
    print("Physical layout:", selected)

    records[label] = {}

    for setting in ss.settings:
        circuit = (
            first if setting == "ZZZ"
            else compile_setting(setting, level, selected)
        )

        check(
            circuit.num_qubits == 20,
            f"{label} {setting}: full backend width"
        )

        record = validate_probabilities(
            circuit, backend.target,
            selected, setting
        )

        records[label][setting] = record

        check(
            len(record["probabilities"]) == 8,
            f"{label} {setting}: compressed probabilities"
        )

        check(
            ss.signatures_match(
                records[label]["ZZZ"]["preparation"],
                record["preparation"]
            ),
            f"{label} {setting}: preparation consistency"
        )

print()
print("=== ADVERSARIAL VALIDATION ===")

def rejected(function, expected_message):
    try:
        function()
    except RuntimeError as exc:
        require(expected_message in str(exc),
                f"Unexpected rejection reason: {exc}")
        print("Rejection reason:", str(exc))
        return True

    return False

valid = compile_setting("ZZZ", 1, [7, 8, 9])

check(
    rejected(
        lambda: compressed_circuit(
            valid, backend.target, [7, 7, 9]
        ),
        "Duplicate physical qubits"
    ),
    "Duplicate physical qubits rejected"
)

check(
    rejected(
        lambda: compressed_circuit(
            valid, backend.target, [7, 8, 20]
        ),
        "Invalid physical qubit index"
    ),
    "Out-of-range physical qubit rejected"
)

check(
    rejected(
        lambda: compressed_circuit(
            valid, backend.target, [9, 8, 7]
        ),
        "Initial layout mismatch"
    ),
    "Incorrect physical mapping rejected"
)

outside = valid.copy()
outside.x(0)

check(
    rejected(
        lambda: compressed_circuit(
            outside, backend.target, [7, 8, 9]
        ),
        "Operation outside selected qubits"
    ),
    "Operation outside selected qubits rejected"
)

after_measurement = valid.copy()
after_measurement.x(7)

check(
    rejected(
        lambda: compressed_circuit(
            after_measurement, backend.target, [7, 8, 9]
        ),
        "Quantum operation after measurement"
    ),
    "Post-measurement gate rejected"
)

duplicate_measurement = valid.copy()
duplicate_measurement.measure(7, 0)

check(
    rejected(
        lambda: compressed_circuit(
            duplicate_measurement,
            backend.target, [7, 8, 9]
        ),
        "Duplicate classical measurement"
    ),
    "Duplicate measurement rejected"
)

require(len(checks) == 66,
        "Unexpected test count")

require(digest(foundation.read_bytes()) == expected,
        "Foundation changed")

require(
    sidecar.read_bytes() ==
    f"{expected}  {foundation.name}\n".encode("ascii"),
    "Foundation sidecar changed"
)

print()
print("=== STEP 143A.3C FINAL SUMMARY ===")
print("Synthetic backend width: 20")
print("Compressed simulation width: 3")
print("Compilation strategies: 4/4")
print("Measurement settings per strategy: 5/5")
print("Compiled circuits validated: 20/20")
print("Individual validation checks: 66/66")
print("Adversarial rejection tests: 6/6")
print("Foundation unchanged: PASS")
print("Foundation sidecar unchanged: PASS")
print("Files created: 0")
print("Files modified: 0")
print("Hardware jobs submitted: 0")
print("COMPRESSED CIRCUIT VALIDATION: PASS")