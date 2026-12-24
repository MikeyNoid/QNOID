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
