"""QNOID SmartSelect v0.4.0 mathematical foundation.

Validated functions extracted from preserved research sources.
Development component only; no hardware submission capability.
"""

import math
import random
from scipy.stats import beta
from qiskit import QuantumCircuit

VERSION = "0.4.0"
DEVELOPMENT_STATUS = "foundation_pending_integration"

settings = ("ZZZ", "XXX", "XYY", "YXY", "YYX")

WEIGHTS = {
    "ZZZ": 0.5,
    "XXX": 0.25,
    "XYY": 0.25,
    "YXY": 0.25,
    "YYX": 0.25
}

FAMILY_SIZE = 45
FAMILY_ALPHA = 0.05
LOCAL_ALPHA = FAMILY_ALPHA / FAMILY_SIZE


def require(condition, message):
    if not condition:
        raise RuntimeError(message)



# Source: tests/test_preparation_consistency_combined.py
# SHA256: 88266c593794632096d6f105ffb4d3755a8e280af5aa5867d9a362f986e1878f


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


# Source: tests/test_three_qubit_ranking_original.py
# SHA256: 5447d15dba0f82b63ca91886e22a3b49633910fb711136611312ffb11929b586


def valid_error(value):
    return (
        isinstance(value, (int, float))
        and not isinstance(value, bool)
        and math.isfinite(value)
        and 0 <= value <= 1
    )


def normalise_edges(cz_errors):
    edges = {}

    for pair, error in cz_errors.items():
        if len(pair) != 2 or pair[0] == pair[1]:
            continue

        if not valid_error(error):
            continue

        key = tuple(sorted(pair))
        value = float(error)

        if key not in edges or value < edges[key]:
            edges[key] = value

    return edges


def rank_chains(readout, cz_errors):
    edges = normalise_edges(cz_errors)
    adjacency = {}

    for a, b in edges:
        adjacency.setdefault(a, set()).add(b)
        adjacency.setdefault(b, set()).add(a)

    rows = []

    for b in sorted(adjacency):
        neighbours = sorted(adjacency[b])

        for i, a in enumerate(neighbours):
            for c in neighbours[i + 1:]:

                chain = (a, b, c)

                if not all(
                    valid_error(readout.get(q))
                    for q in chain
                ):
                    continue

                gate_errors = [
                    edges[tuple(sorted((a, b)))],
                    edges[tuple(sorted((b, c)))]
                ]

                readout_errors = [
                    float(readout[q]) for q in chain
                ]

                score = math.fsum(
                    gate_errors + readout_errors
                )

                rows.append({
                    "chain": list(chain),
                    "cz_errors": gate_errors,
                    "readout_errors": readout_errors,
                    "score": score
                })

    return sorted(
        rows,
        key=lambda row: (
            row["score"],
            row["chain"]
        )
    )


def select_random_chains(ranks, excluded, count, seed):
    candidates = [
        row for row in ranks
        if tuple(row["chain"]) not in excluded
    ]

    if not 1 <= count <= len(candidates):
        raise ValueError("Insufficient eligible chains")

    return random.Random(seed).sample(candidates, count)


# Source: tests/test_ghz_boundary_statistics_original.py
# SHA256: 153673f8fef462515d6e90e80e74a8d4a1e7e995bc64af6b16eceb23e2b7ff47


def interval(k, n):
    require(type(k) is int and type(n) is int,
            "Counts must be integers")

    require(n >= 2 and 0 <= k <= n,
            "Invalid binomial counts")

    lower = (
        0.0 if k == 0 else
        float(beta.ppf(LOCAL_ALPHA / 2, k, n-k+1))
    )

    upper = (
        1.0 if k == n else
        float(beta.ppf(1-LOCAL_ALPHA / 2, k+1, n-k))
    )

    require(
        math.isfinite(lower) and math.isfinite(upper),
        "Nonfinite confidence interval"
    )

    require(0 <= lower <= k/n <= upper <= 1,
            "Invalid confidence interval")

    return lower, upper


def analyse(counts):
    require(set(counts) == set(WEIGHTS),
            "Unexpected measurement settings")

    estimates = []
    lower_terms = []
    upper_terms = []
    variances = []

    for setting, weight in WEIGHTS.items():
        k, n = counts[setting]
        lower, upper = interval(k, n)
        p = k/n

        estimates.append(weight*p)
        lower_terms.append(weight*lower)
        upper_terms.append(weight*upper)
        variances.append(weight**2*p*(1-p)/(n-1))

    fidelity = math.fsum(estimates)-0.5
    lower = math.fsum(lower_terms)-0.5
    upper = math.fsum(upper_terms)-0.5

    return {
        "fidelity": fidelity,
        "lower": lower,
        "upper": upper,
        "variance": math.fsum(variances),
        "entanglement": lower > 0.5
    }


def random_mean(groups):
    require(len(groups) == 5,
            "Exactly five random controls required")

    return {
        key: math.fsum(g[key] for g in groups)/5
        for key in ("fidelity", "lower", "upper")
    }


def compare(a, b):
    lower = a["lower"]-b["upper"]
    upper = a["upper"]-b["lower"]
    difference = a["fidelity"]-b["fidelity"]

    require(lower-1e-12 <= difference <= upper+1e-12,
            "Difference outside confidence interval")

    return {
        "difference": difference,
        "lower": lower,
        "upper": upper,
        "positive": lower > 0,
        "negative": upper < 0
    }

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
