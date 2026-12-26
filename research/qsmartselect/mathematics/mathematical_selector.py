import json
from pathlib import Path

from qiskit import transpile
from qiskit.circuit.library import (
    DraperQFTAdder,
    CDKMRippleCarryAdder,
    VBERippleCarryAdder,
)

ARCHITECTURES = {
    "DRAPER_QFT": lambda w: DraperQFTAdder(w, kind="fixed"),
    "CDK_RIPPLE": lambda w: CDKMRippleCarryAdder(w, kind="fixed"),
    "VBE_RIPPLE": lambda w: VBERippleCarryAdder(w, kind="full"),
}

OBJECTIVES = {
    "MIN_GATES": (1.0, 0.0, 0.0),
    "MIN_DEPTH": (0.0, 1.0, 0.0),
    "MIN_QUBITS": (0.0, 0.0, 1.0),
    "BALANCED": (0.4, 0.3, 0.3),
}

def compile_candidate(name, builder, width):
    circuit = builder(width)

    compiled = transpile(
        circuit,
        basis_gates=["u", "cx"],
        optimization_level=2,
        seed_transpiler=7,
    )

    operations = compiled.count_ops()

    return {
        "architecture": name,
        "width": width,
        "logical_qubits": circuit.num_qubits,
        "compiled_qubits": compiled.num_qubits,
        "gates": compiled.size(),
        "depth": compiled.depth(),
        "cx": operations.get("cx", 0),
    }

def pareto_frontier(candidates):
    frontier = []

    for candidate in candidates:
        dominated = any(
            all(other[key] <= candidate[key]
                for key in ("gates", "depth", "logical_qubits"))
            and any(other[key] < candidate[key]
                    for key in ("gates", "depth", "logical_qubits"))
            for other in candidates
            if other is not candidate
        )

        if not dominated:
            frontier.append(candidate["architecture"])

    return frontier

def rank_candidates(candidates, objective):
    weights = OBJECTIVES[objective]

    keys = ("gates", "depth", "logical_qubits")

    minima = {
        key: min(c[key] for c in candidates)
        for key in keys
    }

    ranked = []

    for candidate in candidates:
        score = sum(
            weight * candidate[key] / minima[key]
            for weight, key in zip(weights, keys)
        )

        ranked.append({
            **candidate,
            "score": round(score, 8),
        })

    return sorted(
        ranked,
        key=lambda x: (
            x["score"], x["gates"], x["depth"], x["logical_qubits"]
        )
    )

def run_selector(width):
    candidates = [
        compile_candidate(name, builder, width)
        for name, builder in ARCHITECTURES.items()
    ]

    rankings = {
        objective: rank_candidates(candidates, objective)
        for objective in OBJECTIVES
    }

    return {
        "width": width,
        "candidates": candidates,
        "pareto_frontier": pareto_frontier(candidates),
        "rankings": rankings,
    }

def main():
    print("QNOID SMARTSELECT MATHEMATICAL SELECTOR")
    print("VERSION: 0.1.0")
    print("QISKIT: 2.6.3")
    print("BASIS: u, cx")
    print("OPTIMISATION LEVEL: 2")
    print("SEED: 7")

    results = []

    for width in (4, 6, 8):
        print("\n" + "="*55)
        print("ARITHMETIC WIDTH:", width)

        result = run_selector(width)
        results.append(result)

        print("PARETO FRONTIER:", result["pareto_frontier"])

        for objective, ranking in result["rankings"].items():
            winner = ranking[0]

            print("\nOBJECTIVE:", objective)
            print("WINNER:", winner["architecture"])
            print("GATES:", winner["gates"])
            print("DEPTH:", winner["depth"])
            print("QUBITS:", winner["logical_qubits"])
            print("SCORE:", winner["score"])

    output = Path(__file__).with_name("selector_results.json")

    output.write_text(
        json.dumps(results, indent=2),
        encoding="utf-8",
    )

    print("\nWIDTHS TESTED:", len(results))
    print("CANDIDATES:", sum(len(r["candidates"]) for r in results))
    print("OBJECTIVES:", len(OBJECTIVES))
    print("RESULTS:", output)
    print("SELECTOR COMPLETE")

if __name__ == "__main__":
    main()
