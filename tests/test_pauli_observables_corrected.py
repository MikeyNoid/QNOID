import ast
import hashlib
import numpy as np
from pathlib import Path
from qiskit import QuantumCircuit
from qiskit.quantum_info import Operator, Pauli
from qiskit.providers.fake_provider import GenericBackendV2
from qiskit.transpiler import generate_preset_pass_manager
from qiskit.circuit import CircuitInstruction
from qiskit.circuit.library import XGate, RZGate

print("=== STEP 143A.3E.8B - EXACT PAULI OBSERVABLE VALIDATION ===")

def require(condition, message):
    if not condition:
        raise RuntimeError(message)

def digest(data):
    return hashlib.sha256(data).hexdigest()

pins = {
    "smartselect_v040_foundation.py":
        "72e372c4a593f358040861b95ff8036efc4f90a16418a08e73dcf5609fd1728d",
    "tests/test_compressed_circuit_corrected.py":
        "692d2938b0c49e6670847b41b57a983f57abde724a162593c8ef76e4be61d026",
    "tests/test_raw_measurement_original.py":
        "9ff90a3b4aefe2d12b9f57ca96a474f83e9bb7e9f85481acdcb85318ce3fb4ea",
    "tests/test_circuit_safeguards_original.py":
        "b14ee56c5b9163f5732353c8e7ac935197bf93f1d72d1b82ff31bc9c877af030"
}

protected = {}
sources = {}

for name, expected in pins.items():
    path = Path(name)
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

    protected[path] = expected
    protected[sidecar] = digest(sidecar_data)
    sources[name] = data.decode("utf-8")

    print("SOURCE AND SIDECAR PASS:", name)

foundation = "smartselect_v040_foundation.py"
compressed = "tests/test_compressed_circuit_corrected.py"
raw = "tests/test_raw_measurement_original.py"
guard_source = "tests/test_circuit_safeguards_original.py"

selection = {
    compressed: (
        "compressed_circuit",
        "probabilities",
        "validate_probabilities"
    ),
    raw: (
        "valid_bitstring",
        "validate_measurement",
        "favourable",
        "extract_measurement"
    )
}

parts = [sources[foundation].rstrip()]

for name, selected in selection.items():
    tree = ast.parse(sources[name])

    available = {
        node.name: node
        for node in tree.body
        if isinstance(node, ast.FunctionDef)
    }

    for function_name in selected:
        parts.append(
            ast.get_source_segment(
                sources[name],
                available[function_name]
            )
        )

candidate = "\n\n".join(parts) + "\n"

require(
    digest(candidate.encode("utf-8")) ==
    "97d9cfa691397747ec3d430f4782a92b03dc36ce318b0a3535b7ffeafb324cea",
    "Original candidate fingerprint mismatch"
)

tree = ast.parse(sources[guard_source])

def embedded_string(name):
    matches = [
        node for node in tree.body
        if isinstance(node, ast.Assign)
        and any(
            isinstance(target, ast.Name)
            and target.id == name
            for target in node.targets
        )
    ]

    require(len(matches) == 1,
            f"Embedded assignment mismatch: {name}")

    value = ast.literal_eval(matches[0].value)

    require(isinstance(value, str),
            f"Invalid embedded source: {name}")

    return value

extension = embedded_string("extension")
safeguards = embedded_string("safeguards")

resolved = candidate + "\n" + extension
guarded = resolved + "\n" + safeguards

require(
    digest(resolved.encode("utf-8")) ==
    "ba539b5dbadc9f0c32ef7c6fc14788145c4dbc3f5a21b0af7ff20a4567ccd975",
    "Resolved candidate fingerprint mismatch"
)

require(
    digest(guarded.encode("utf-8")) ==
    "b4417a0a012388d552985a6382a28f33ba92c77da81b7ec9d19d1d08b38515b9",
    "Guarded candidate fingerprint mismatch"
)

print("Guarded candidate fingerprint: PASS")

observable_extension = '''
import numpy as np
from qiskit.quantum_info import Operator, Pauli


def validate_measurement_observables(
        circuit, target, selected, setting):

    require(setting in SETTINGS,
            "Invalid observable setting")

    selected = list(selected)

    result = validate_guarded_circuit(
        circuit, target, selected, setting
    )

    rotations = {
        physical: QuantumCircuit(1)
        for physical in selected
    }

    after_barrier = False

    for instruction in circuit.data:
        operation = instruction.operation
        name = operation.name

        if name == "barrier":
            after_barrier = True
            continue

        if not after_barrier or name == "measure":
            continue

        require(len(instruction.qubits) == 1,
                "Nonlocal measurement rotation")

        physical = circuit.find_bit(
            instruction.qubits[0]
        ).index

        require(physical in rotations,
                "Unexpected measurement qubit")

        rotations[physical].append(operation, [0])

    z = Pauli("Z").to_matrix()
    records = []

    for logical, basis in enumerate(reversed(setting)):
        physical = selected[logical]

        unitary = Operator(
            rotations[physical]
        ).data

        actual = unitary.conj().T @ z @ unitary
        expected = Pauli(basis).to_matrix()

        error = float(
            np.max(np.abs(actual - expected))
        )

        require(
            np.isfinite(error) and error <= 1e-10,
            f"Observable mismatch: logical {logical} expected {basis}"
        )

        records.append({
            "logical_qubit": logical,
            "physical_qubit": physical,
            "basis": basis,
            "maximum_matrix_error": error
        })

    result["measurement_observables_verified"] = True
    result["measurement_observables"] = records

    return result
'''

extended = guarded + "\n" + observable_extension

old_functions = {
    node.name: node
    for node in ast.parse(guarded).body
    if isinstance(node, ast.FunctionDef)
}

new_functions = {
    node.name: node
    for node in ast.parse(extended).body
    if isinstance(node, ast.FunctionDef)
}

require(len(old_functions) == 25,
        "Original function inventory mismatch")

require(len(new_functions) == 26,
        "Extended function inventory mismatch")

for name, node in old_functions.items():
    require(
        ast.dump(node, include_attributes=False) ==
        ast.dump(new_functions[name],
                 include_attributes=False),
        f"Original function modified: {name}"
    )

print("Original functions unchanged: 25/25")
print("Additional observable functions: 1/1")

namespace = {
    "__name__": "observable_validation_preview"
}

passed = 0
positive = 0
observables = 0
negative = 0

def check(condition, message):
    global passed

    require(condition, message)
    passed += 1

    print(f"PASS {passed:02d}: {message}")

try:
    exec(
        compile(extended, "<observable-preview>", "exec"),
        namespace
    )

    edges = []

    for i in range(19):
        edges.extend([
            [i, i + 1],
            [i + 1, i]
        ])

    backend = GenericBackendV2(
        num_qubits=20,
        basis_gates=["id", "rz", "sx", "x", "cz"],
        coupling_map=edges,
        seed=5012,
        noise_info=True
    )

    def compile_setting(setting, level, selected=None):
        manager = generate_preset_pass_manager(
            backend=backend,
            optimization_level=level,
            seed_transpiler=5012,
            initial_layout=selected
        )

        return manager.run(
            namespace["measured_ghz"](setting)
        )

    strategies = [
        ("fixed_forward", 1, [7, 8, 9]),
        ("fixed_reverse", 1, [9, 8, 7]),
        ("default_auto", 1, None),
        ("native_auto", 3, None)
    ]

    print()
    print("=== POSITIVE OBSERVABLE VALIDATION ===")

    for label, level, selected in strategies:
        if selected is None:
            discovery = compile_setting("ZZZ", level)

            selected = namespace["initial_mapping"](
                discovery
            )

        print()
        print("Strategy:", label)
        print("Selected layout:", selected)

        for setting in namespace["SETTINGS"]:
            compiled = compile_setting(
                setting, level, selected
            )

            result = namespace[
                "validate_measurement_observables"
            ](
                compiled,
                backend.target,
                selected,
                setting
            )

            require(
                result["measurement_observables_verified"],
                "Observable verification missing"
            )

            records = result["measurement_observables"]

            require(len(records) == 3,
                    "Observable inventory mismatch")

            for logical, record in enumerate(records):
                check(
                    record["logical_qubit"] == logical
                    and record["physical_qubit"] ==
                    selected[logical]
                    and record["basis"] ==
                    setting[::-1][logical]
                    and record["maximum_matrix_error"] <= 1e-10,
                    f"{label} {setting} logical {logical}: "
                    f"exact {record['basis']} observable"
                )

                print(
                    "  Maximum matrix error:",
                    record["maximum_matrix_error"]
                )

                observables += 1

            positive += 1

    print()
    print("=== ADVERSARIAL OBSERVABLE VALIDATION ===")

    selected = [7, 8, 9]

    for setting in namespace["SETTINGS"]:
        original = compile_setting(
            setting, 1, selected
        )

        altered = original.copy()

        measurement_index = next(
            i for i, instruction in enumerate(altered.data)
            if instruction.operation.name == "measure"
        )

        for physical in (selected if setting == "ZZZ" else selected[:2]):
            altered.data.insert(
                measurement_index,
                CircuitInstruction(
                    XGate(),
                    (altered.qubits[physical],),
                    ()
                )
            )

        previous = namespace["validate_guarded_circuit"](
            altered,
            backend.target,
            selected,
            setting
        )

        check(
            previous["setting"] == setting,
            f"{setting}: previous validator accepts probability-preserving output flips"
        )

        try:
            namespace["validate_measurement_observables"](
                altered,
                backend.target,
                selected,
                setting
            )
        except RuntimeError as error:
            expected = (
                "Observable mismatch: logical 0 expected "
                + setting[-1]
            )

            require(str(error) == expected,
                    f"Unexpected rejection reason: {error}")

            check(
                True,
                f"{setting}: exact observable validator rejects flips"
            )

            print("  Rejection reason:", str(error))
            negative += 1
        else:
            raise RuntimeError(
                f"Incorrect observables accepted: {setting}"
            )

    print()
    print("=== PHASE EQUIVALENCE VALIDATION ===")

    original = compile_setting(
        "XXX", 1, selected
    )

    altered = original.copy()

    measurement_index = next(
        i for i, instruction in enumerate(altered.data)
        if instruction.operation.name == "measure"
    )

    altered.data.insert(
        measurement_index,
        CircuitInstruction(
            RZGate(0.37),
            (altered.qubits[selected[0]],),
            ()
        )
    )

    result = namespace[
        "validate_measurement_observables"
    ](
        altered,
        backend.target,
        selected,
        "XXX"
    )

    check(
        result["measurement_observables_verified"],
        "Accept final Z rotation preserving measurement observable"
    )

    require(positive == 20,
            "Positive circuit inventory mismatch")

    require(observables == 60,
            "Observable inventory mismatch")

    require(negative == 5,
            "Adversarial rejection inventory mismatch")

    require(passed == 71,
            f"Unexpected validation count: {passed}")

    print()
    print("=== EXTENDED CANDIDATE FINGERPRINT ===")
    print("Candidate bytes:", len(extended.encode("utf-8")))
    print("Candidate SHA256:", digest(extended.encode("utf-8")))
    print(
        "Observable extension SHA256:",
        digest(observable_extension.encode("utf-8"))
    )

finally:
    print()
    print("=== FINAL SOURCE INTEGRITY ===")

    for path, expected in protected.items():
        require(digest(path.read_bytes()) == expected,
                f"Protected file changed: {path}")

        print("UNCHANGED:", path.as_posix())

print()
print("=== STEP 143A.3E.8B FINAL SUMMARY ===")
print("Pinned sources verified: 4/4")
print("Guarded candidate fingerprint: PASS")
print("Original functions unchanged: 25/25")
print("Additional observable functions: 1/1")
print("Compilation strategies: 4/4")
print("Positive circuits validated:", f"{positive}/20")
print("Individual observables validated:", f"{observables}/60")
print("Adversarial rejection tests:", f"{negative}/5")
print("Total validation checks:", f"{passed}/71")
print("Protected source files unchanged: 8/8")
print("Files intentionally created: 0")
print("Hardware jobs submitted: 0")
print("EXACT PAULI OBSERVABLE VALIDATION: PASS")