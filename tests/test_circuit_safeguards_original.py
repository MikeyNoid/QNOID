import ast
import hashlib
import math
from pathlib import Path
from qiskit import QuantumCircuit
from qiskit.quantum_info import Statevector
from qiskit.providers.fake_provider import GenericBackendV2
from qiskit.transpiler import generate_preset_pass_manager

print("=== STEP 143A.3E.5 - ADDITIONAL CIRCUIT SAFEGUARDS ===")

def require(condition, message):
    if not condition:
        raise RuntimeError(message)

def digest(data):
    return hashlib.sha256(data).hexdigest()

root = Path.cwd().resolve()

require(root == (Path.home() / "QNOID").resolve(),
        "Unexpected repository location")

pins = {
    "smartselect_v040_foundation.py":
        "72e372c4a593f358040861b95ff8036efc4f90a16418a08e73dcf5609fd1728d",
    "tests/test_compressed_circuit_corrected.py":
        "692d2938b0c49e6670847b41b57a983f57abde724a162593c8ef76e4be61d026",
    "tests/test_raw_measurement_original.py":
        "9ff90a3b4aefe2d12b9f57ca96a474f83e9bb7e9f85481acdcb85318ce3fb4ea"
}

protected = {}
sources = {}

print()
print("=== PINNED SOURCE PREFLIGHT ===")

for name, expected in pins.items():
    path = root / name
    sidecar = path.with_suffix(".sha256")

    data = path.read_bytes()
    sidecar_data = sidecar.read_bytes()

    require(digest(data) == expected,
            f"Source mismatch: {name}")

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
        require(function_name in available,
                f"Missing function: {function_name}")

        segment = ast.get_source_segment(
            sources[name],
            available[function_name]
        )

        require(segment is not None,
                "Source extraction failed")

        parts.append(segment)

candidate = "\n\n".join(parts) + "\n"

require(
    digest(candidate.encode("utf-8")) ==
    "97d9cfa691397747ec3d430f4782a92b03dc36ce318b0a3535b7ffeafb324cea",
    "Original candidate fingerprint mismatch"
)

extension = """
from collections import Counter
from types import SimpleNamespace
from qiskit.quantum_info import Statevector

SETTINGS = ("ZZZ", "XXX", "XYY", "YXY", "YYX")
OUTCOMES = tuple(format(i, "03b") for i in range(8))

ss = SimpleNamespace(
    initial_mapping=initial_mapping,
    final_mapping=final_mapping,
    measurement_mapping=measurement_mapping,
    measured_ghz=measured_ghz,
    preparation_signature=preparation_signature,
    signatures_match=signatures_match
)
"""

resolved = candidate + "\n" + extension

require(len(resolved.encode("utf-8")) == 15393,
        "Resolved candidate size mismatch")

require(
    digest(resolved.encode("utf-8")) ==
    "ba539b5dbadc9f0c32ef7c6fc14788145c4dbc3f5a21b0af7ff20a4567ccd975",
    "Resolved candidate fingerprint mismatch"
)

print("Resolved integration candidate: PASS")

safeguards = '''
def validate_preparation_and_locality(circuit, target, selected):
    selected = list(selected)

    compressed, gates = compressed_circuit(
        circuit, target, selected
    )

    mapping = {
        physical: logical
        for logical, physical in enumerate(selected)
    }

    preparation = QuantumCircuit(3)
    after_barrier = False

    for instruction in circuit.data:
        operation = instruction.operation
        name = operation.name

        if name == "barrier":
            after_barrier = True
            continue

        if name == "measure":
            continue

        physical = tuple(
            circuit.find_bit(q).index
            for q in instruction.qubits
        )

        if after_barrier:
            require(
                len(physical) == 1,
                "Nonlocal gate after preparation barrier"
            )
        else:
            preparation.append(
                operation,
                [mapping[q] for q in physical]
            )

    actual = Statevector.from_instruction(preparation)
    expected = Statevector.from_instruction(ghz())

    require(
        actual.equiv(
            expected,
            rtol=0,
            atol=1e-10
        ),
        "Preparation state is not ideal GHZ"
    )

    return {
        "preparation_state_verified": True,
        "measurement_locality_verified": True
    }


def validate_guarded_circuit(compiled, target, selected, setting):
    safeguards = validate_preparation_and_locality(
        compiled, target, selected
    )

    result = validate_probabilities(
        compiled, target, selected, setting
    )

    result.update(safeguards)

    return result
'''

guarded = resolved + "\n" + safeguards

original_tree = ast.parse(resolved)
guarded_tree = ast.parse(guarded)

original_functions = {
    node.name: node
    for node in original_tree.body
    if isinstance(node, ast.FunctionDef)
}

guarded_functions = {
    node.name: node
    for node in guarded_tree.body
    if isinstance(node, ast.FunctionDef)
}

require(len(original_functions) == 23,
        "Original function count mismatch")

require(len(guarded_functions) == 25,
        "Guarded function count mismatch")

for name, node in original_functions.items():
    require(
        ast.dump(node, include_attributes=False) ==
        ast.dump(
            guarded_functions[name],
            include_attributes=False
        ),
        f"Original function modified: {name}"
    )

print("Original function equivalence: 23/23")
print("New safeguard functions: 2/2")

namespace = {
    "__name__": "smartselect_guarded_preview"
}

passed = 0
positive = 0
negative = 0

def check(condition, message):
    global passed

    require(condition, message)
    passed += 1

    print(f"PASS {passed:02d}: {message}")

def rejected(action, expected, message):
    try:
        action()
    except RuntimeError as error:
        require(
            str(error) == expected,
            f"Unexpected rejection reason: {error}"
        )

        check(True, message)
        print("  Rejection reason:", str(error))
    else:
        raise RuntimeError(
            f"Invalid circuit accepted: {message}"
        )

try:
    exec(
        compile(guarded, "<guarded-preview>", "exec"),
        namespace
    )

    print()
    print("=== SYNTHETIC BACKEND ===")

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
    print("=== POSITIVE CIRCUIT VALIDATION ===")

    for label, level, selected in strategies:
        if selected is None:
            discovery = compile_setting("ZZZ", level)

            selected = namespace["initial_mapping"](
                discovery
            )

        reference_signature = None

        print()
        print("Strategy:", label)
        print("Selected layout:", selected)

        for setting in namespace["SETTINGS"]:
            compiled = compile_setting(
                setting, level, selected
            )

            result = namespace["validate_guarded_circuit"](
                compiled,
                backend.target,
                selected,
                setting
            )

            check(
                result["preparation_state_verified"] is True,
                f"{label} {setting}: ideal GHZ preparation"
            )

            check(
                result["measurement_locality_verified"] is True,
                f"{label} {setting}: measurement locality"
            )

            if reference_signature is None:
                reference_signature = result["preparation"]

            check(
                namespace["signatures_match"](
                    reference_signature,
                    result["preparation"]
                ),
                f"{label} {setting}: preparation consistency"
            )

            positive += 1

    require(positive == 20,
            "Positive circuit inventory mismatch")

    print()
    print("=== ADVERSARIAL CIRCUIT VALIDATION ===")

    selected = [7, 8, 9]

    original = compile_setting(
        "ZZZ", 1, selected
    )

    barrier_index = next(
        i for i, instruction in enumerate(original.data)
        if instruction.operation.name == "barrier"
    )

    from qiskit.circuit import CircuitInstruction
    from qiskit.circuit.library import CZGate, XGate, RZGate

    nonlocal_gate = original.copy()

    nonlocal_gate.data.insert(
        barrier_index + 1,
        CircuitInstruction(
            CZGate(),
            (
                nonlocal_gate.qubits[7],
                nonlocal_gate.qubits[8]
            ),
            ()
        )
    )

    old_result = namespace["validate_probabilities"](
        nonlocal_gate,
        backend.target,
        selected,
        "ZZZ"
    )

    check(
        old_result["setting"] == "ZZZ",
        "Original validator accepts phase-only CZ alteration"
    )

    rejected(
        lambda: namespace["validate_guarded_circuit"](
            nonlocal_gate,
            backend.target,
            selected,
            "ZZZ"
        ),
        "Nonlocal gate after preparation barrier",
        "Reject post-barrier CZ gate"
    )

    negative += 1

    wrong_population = original.copy()

    wrong_population.data.insert(
        barrier_index,
        CircuitInstruction(
            XGate(),
            (wrong_population.qubits[7],),
            ()
        )
    )

    rejected(
        lambda: namespace["validate_guarded_circuit"](
            wrong_population,
            backend.target,
            selected,
            "ZZZ"
        ),
        "Preparation state is not ideal GHZ",
        "Reject incorrect GHZ population"
    )

    negative += 1

    wrong_phase = original.copy()

    wrong_phase.data.insert(
        barrier_index,
        CircuitInstruction(
            RZGate(math.pi),
            (wrong_phase.qubits[7],),
            ()
        )
    )

    old_result = namespace["validate_probabilities"](
        wrong_phase,
        backend.target,
        selected,
        "ZZZ"
    )

    check(
        old_result["setting"] == "ZZZ",
        "Original validator accepts opposite-phase ZZZ state"
    )

    rejected(
        lambda: namespace["validate_guarded_circuit"](
            wrong_phase,
            backend.target,
            selected,
            "ZZZ"
        ),
        "Preparation state is not ideal GHZ",
        "Reject incorrect GHZ relative phase"
    )

    negative += 1

    global_phase = original.copy()
    global_phase.global_phase += 0.37

    result = namespace["validate_guarded_circuit"](
        global_phase,
        backend.target,
        selected,
        "ZZZ"
    )

    check(
        result["preparation_state_verified"] is True,
        "Accept physically irrelevant global phase"
    )

    require(negative == 3,
            "Adversarial rejection inventory mismatch")

    require(passed == 66,
            f"Unexpected validation count: {passed}")

    print()
    print("=== GUARDED CANDIDATE FINGERPRINT ===")

    print("Candidate bytes:",
          len(guarded.encode("utf-8")))

    print("Candidate SHA256:",
          digest(guarded.encode("utf-8")))

    print("Safeguard source SHA256:",
          digest(safeguards.encode("utf-8")))

finally:
    print()
    print("=== FINAL SOURCE INTEGRITY ===")

    for path, expected in protected.items():
        require(
            digest(path.read_bytes()) == expected,
            f"Protected file changed: {path}"
        )

        print("UNCHANGED:",
              path.relative_to(root).as_posix())

print()
print("=== STEP 143A.3E.5 FINAL SUMMARY ===")
print("Pinned sources verified: 3/3")
print("Resolved candidate fingerprint: PASS")
print("Original functions unchanged: 23/23")
print("Additional safeguard functions: 2/2")
print("Compilation strategies: 4/4")
print("Positive circuits validated:", f"{positive}/20")
print("Adversarial rejection tests:", f"{negative}/3")
print("Total validation checks:", f"{passed}/66")
print("Protected files unchanged: 6/6")
print("Files intentionally created: 0")
print("Hardware jobs submitted: 0")
print("ADDITIONAL CIRCUIT SAFEGUARDS: PASS")