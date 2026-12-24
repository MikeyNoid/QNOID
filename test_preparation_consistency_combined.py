import hashlib
import zipfile
import math
from pathlib import Path

import qiskit
from qiskit import QuantumCircuit, transpile
from qiskit.providers.fake_provider import GenericBackendV2
from qiskit.quantum_info import Statevector

def require(condition, message):
    if not condition:
        raise RuntimeError(message)

def digest(data):
    return hashlib.sha256(data).hexdigest()

print("=== STEP 143A.2E.1 - NATIVE OPTIMISATION VALIDATION ===")

root = Path.cwd().resolve()
archive = Path.home() / "Downloads" / "QNOID-main (20).zip"

archive_pin = "dd2c2b20fddce8cd45ee07b6fba1d9eabfd950b358d7b94cabfac3db757dd35e"

require(root == (Path.home() / "QNOID").resolve(),
        "Unexpected repository location")

require(digest(archive.read_bytes()) == archive_pin,
        "Trusted archive mismatch")

protected = {}

with zipfile.ZipFile(archive) as z:
    for entry in z.infolist():
        if entry.is_dir():
            continue

        relative = Path(*Path(entry.filename).parts[1:])
        path = (root / relative).resolve()

        require(path.is_relative_to(root), "Unsafe path")
        require(path not in protected, "Duplicate path")

        expected = digest(z.read(entry))

        require(digest(path.read_bytes()) == expected,
                f"Historical mismatch: {relative}")

        protected[path] = expected
        print("PREFLIGHT PASS:", relative.as_posix())

require(len(protected) == 159,
        "Unexpected historical file count")

print()
print("=== LOCAL COMPILATION ENVIRONMENT ===")
print("Qiskit version:", qiskit.__version__)

seed = 5012
settings = ("ZZZ", "XXX", "XYY", "YXY", "YYX")

undirected_edges = [
    (0, 1),
    (1, 2),
    (1, 3),
    (3, 4),
    (4, 5),
    (3, 6)
]

coupling = [
    list(pair)
    for a, b in undirected_edges
    for pair in ((a, b), (b, a))
]

backend = GenericBackendV2(
    num_qubits=7,
    basis_gates=["id", "rz", "sx", "x", "cz"],
    coupling_map=coupling,
    seed=seed,
    noise_info=True
)

print("Synthetic backend:", backend.name)
print("Physical qubits:", backend.num_qubits)
print("Coupling map:", coupling)
print("Transpiler seed:", seed)

def ghz():
    circuit = QuantumCircuit(3)
    circuit.h(0)
    circuit.cx(0, 1)
    circuit.cx(1, 2)
    return circuit

def measured_ghz(setting):
    require(setting in settings, "Invalid setting")

    circuit = QuantumCircuit(3, 3)
    circuit.compose(ghz(), inplace=True)

    circuit.barrier()

    for i, basis in enumerate(reversed(setting)):
        if basis == "X":
            circuit.h(i)
        elif basis == "Y":
            circuit.sdg(i)
            circuit.h(i)

    circuit.measure(range(3), range(3))

    return circuit

def initial_mapping(circuit):
    require(circuit.layout is not None,
            "Missing transpiler layout")

    return list(
        circuit.layout.initial_index_layout(
            filter_ancillas=True
        )
    )

def final_mapping(circuit):
    require(circuit.layout is not None,
            "Missing final layout")

    return list(
        circuit.layout.final_index_layout(
            filter_ancillas=True
        )
    )

def measurement_mapping(circuit):
    mapping = {}

    for instruction in circuit.data:
        if instruction.operation.name == "measure":
            physical = circuit.find_bit(
                instruction.qubits[0]
            ).index

            classical = circuit.find_bit(
                instruction.clbits[0]
            ).index

            require(classical not in mapping,
                    "Duplicate classical measurement")

            mapping[classical] = physical

    require(set(mapping) == {0, 1, 2},
            "Incomplete measurement mapping")

    return [mapping[i] for i in range(3)]

def validate_gates(circuit):
    count = 0

    for instruction in circuit.data:
        name = instruction.operation.name

        if name == "barrier":
            continue

        qubits = tuple(
            circuit.find_bit(q).index
            for q in instruction.qubits
        )

        require(
            backend.target.instruction_supported(
                operation_name=name,
                qargs=qubits
            ),
            f"Unsupported instruction: {name} {qubits}"
        )

        count += 1

    return count

def logical_probabilities(circuit):
    mapping = measurement_mapping(circuit)

    unmeasured = circuit.remove_final_measurements(
        inplace=False
    )

    state = Statevector.from_instruction(unmeasured)

    probabilities = state.probabilities_dict(
        qargs=mapping
    )

    return {
        format(i, "03b"): float(
            probabilities.get(format(i, "03b"), 0)
        )
        for i in range(8)
    }

def compare_probabilities(compiled, reference):
    actual = logical_probabilities(compiled)
    expected = logical_probabilities(reference)

    return all(
        math.isclose(
            actual[key],
            expected[key],
            rel_tol=0,
            abs_tol=1e-10
        )
        for key in expected
    )

print()
print("=== AUTOMATIC LAYOUT SELECTION ===")

layouts = {}
checks = 0

def check(condition, name):
    global checks

    require(condition, name)
    checks += 1
    print(f"PASS [{checks:02d}]: {name}")

for level in (1, 3):
    reference = measured_ghz("ZZZ")

    compiled = transpile(
        reference,
        backend=backend,
        optimization_level=level,
        seed_transpiler=seed
    )

    repeated = transpile(
        reference,
        backend=backend,
        optimization_level=level,
        seed_transpiler=seed
    )

    initial = initial_mapping(compiled)
    final = final_mapping(compiled)
    measured = measurement_mapping(compiled)

    layouts[level] = initial

    print()
    print("Optimisation level:", level)
    print("Initial layout:", initial)
    print("Final layout:", final)
    print("Measurement mapping:", measured)
    print("Circuit depth:", compiled.depth())
    print("Gate counts:", dict(compiled.count_ops()))

    check(
        len(initial) == 3
        and len(set(initial)) == 3
        and all(0 <= q < 7 for q in initial),
        f"Level {level}: valid initial layout"
    )

    check(
        initial_mapping(repeated) == initial
        and final_mapping(repeated) == final,
        f"Level {level}: deterministic layout"
    )

    check(
        measured == final,
        f"Level {level}: measurement mapping correct"
    )

    check(
        validate_gates(compiled) > 0,
        f"Level {level}: supported physical instructions"
    )

    check(
        compare_probabilities(compiled, reference),
        f"Level {level}: ideal probabilities preserved"
    )

print()
print("=== FIXED LAYOUT MEASUREMENT VALIDATION ===")

for level in (1, 3):
    selected = layouts[level]
    final_layouts = []

    print()
    print("Optimisation level:", level)
    print("Frozen initial layout:", selected)

    for setting in settings:
        reference = measured_ghz(setting)

        compiled = transpile(
            reference,
            backend=backend,
            initial_layout=selected,
            optimization_level=level,
            seed_transpiler=seed
        )

        initial = initial_mapping(compiled)
        final = final_mapping(compiled)
        measured = measurement_mapping(compiled)

        final_layouts.append(final)

        print()
        print("Setting:", setting)
        print("Initial layout:", initial)
        print("Final layout:", final)
        print("Measurement mapping:", measured)
        print("Depth:", compiled.depth())
        print("Gate counts:", dict(compiled.count_ops()))
        print("Probabilities:", logical_probabilities(compiled))

        check(
            initial == selected,
            f"Level {level} {setting}: initial layout retained"
        )

        check(
            measured == final,
            f"Level {level} {setting}: measurement mapping correct"
        )

        check(
            validate_gates(compiled) > 0,
            f"Level {level} {setting}: supported instructions"
        )

        check(
            compare_probabilities(compiled, reference),
            f"Level {level} {setting}: ideal probabilities preserved"
        )

    check(
        all(layout == final_layouts[0]
            for layout in final_layouts),
        f"Level {level}: consistent final layout across settings"
    )

print()
print("=== POST-VALIDATION VERIFICATION ===")

for path, expected in protected.items():
    require(digest(path.read_bytes()) == expected,
            f"Protected file changed: {path}")

    print("UNCHANGED:", path.relative_to(root).as_posix())

require(digest(archive.read_bytes()) == archive_pin,
        "Historical archive changed")

require(checks == 52, "Unexpected test count")

print()
print("=== STEP 143A.2E.1 FINAL SUMMARY ===")
print("Historical repository preflight: PASS")
print("Synthetic backend qubits: 7")
print("Optimisation levels validated: 2")
print("Default selected layout:", layouts[1])
print("Native selected layout:", layouts[3])
print("Measurement settings per level: 5")
print("Fixed layout circuits validated: 10")
print("Measurement mapping validation: PASS")
print("Ideal probability preservation: PASS")
print("Final layout consistency: PASS")
print(f"Native optimisation validation tests: {checks}/52")
print("Protected repository files unchanged: 159/159")
print("Historical archive unchanged: PASS")
print("Files created: 0")
print("Files modified: 0")
print("New hardware jobs submitted: 0")
print("NATIVE OPTIMISATION VALIDATION: PASS")


print()
print("=== STEP 143A.2E.2 - PREPARATION CONSISTENCY TEST ===")

def preparation_signature(circuit):
    signature = []
    barriers = 0

    for instruction in circuit.data:
        name = instruction.operation.name

        if name == "barrier":
            barriers += 1
            break

        require(name != "measure",
                "Measurement before preparation barrier")

        qubits = tuple(
            circuit.find_bit(q).index
            for q in instruction.qubits
        )

        params = tuple(
            float(p)
            for p in instruction.operation.params
        )

        signature.append((name, qubits, params))

    require(barriers == 1,
            "Preparation barrier missing")

    require(len(signature) > 0,
            "Empty preparation signature")

    return signature

def signatures_match(a, b):
    if len(a) != len(b):
        return False

    for first, second in zip(a, b):
        if first[:2] != second[:2]:
            return False

        if len(first[2]) != len(second[2]):
            return False

        if not all(
            math.isclose(x, y, rel_tol=0, abs_tol=1e-12)
            for x, y in zip(first[2], second[2])
        ):
            return False

    return True

consistent = 0

for level in (1, 3):
    selected = layouts[level]
    baseline = None

    print()
    print("Optimisation level:", level)
    print("Frozen layout:", selected)

    for setting in settings:
        compiled = transpile(
            measured_ghz(setting),
            backend=backend,
            initial_layout=selected,
            optimization_level=level,
            seed_transpiler=seed
        )

        signature = preparation_signature(compiled)

        print()
        print("Setting:", setting)
        print("Preparation gates:", len(signature))

        for gate in signature:
            print(" ", gate)

        if baseline is None:
            baseline = signature

        require(
            signatures_match(signature, baseline),
            f"Preparation mismatch: level {level}, {setting}"
        )

        require(
            sum(g[0] == "cz" for g in signature) == 2,
            "Unexpected preparation CZ count"
        )

        consistent += 1
        print("Preparation consistency: PASS")

print()
print("=== FINAL REPOSITORY VERIFICATION ===")

for path, expected in protected.items():
    require(
        digest(path.read_bytes()) == expected,
        f"Protected file changed: {path}"
    )

    print("UNCHANGED:", path.relative_to(root).as_posix())

require(
    digest(archive.read_bytes()) == archive_pin,
    "Historical archive changed"
)

require(consistent == 10,
        "Unexpected consistency test count")

print()
print("=== STEP 143A.2E.2 FINAL SUMMARY ===")
print("Original validation tests: 52/52")
print("Preparation consistency:", f"{consistent}/10")
print("Optimisation levels validated: 2/2")
print("Preparation CZ count per circuit: 2")
print("Protected repository files unchanged: 159/159")
print("Historical archive unchanged: PASS")
print("Files created: 0")
print("Files modified: 0")
print("New hardware jobs submitted: 0")
print("STATE PREPARATION CONSISTENCY: PASS")