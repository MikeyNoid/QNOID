import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from qiskit import QuantumCircuit

from backends.fake_backends import load_fake_backends
from optimization.compiler import (
    compile_candidate,
    circuit_metrics,
)


def main():
    backends = load_fake_backends()

    # Small topology test, not the full arithmetic benchmark.
    circuit = QuantumCircuit(18)

    for q in range(17):
        circuit.cx(q, q+1)

    print("SMARTSELECT CIRCUIT OPTIMIZER")
    print("OFFLINE COMPILER PREFLIGHT")

    for name, backend in backends.items():
        print("\nBACKEND:", name)
        print("PHYSICAL QUBITS:", backend.num_qubits)

        for method in [None, "sabre"]:
            compiled = compile_candidate(
                circuit,
                backend,
                layout_method=method,
                routing_method="sabre" if method else None,
                seed=7,
            )

            metrics = circuit_metrics(compiled)

            print("LAYOUT:", method or "default")
            print("METRICS:", metrics)

    print("\nPREFLIGHT: PASS")
    print("IBM JOBS SUBMITTED: 0")


if __name__ == "__main__":
    main()
