import sys
import json
import statistics
from pathlib import Path
from collections import Counter

ROOT = Path(r"C:\Users\Owner\QNOID_Research_Upload\research\smartselect_circuit_optimizer")
sys.path.insert(0, str(ROOT))

from backends.fake_backends import load_fake_backends
from optimization.compiler import compile_candidate
import qiskit.synthesis.multi_controlled as mcx

calibration = json.loads(
    (ROOT / "experiments/experiment_002_calibration/calibration_results.json")
    .read_text(encoding="utf-8")
)

calibrations = {}

for backend_data in calibration["results"]:
    lookup = {}
    for record in backend_data["gate_calibrations"]:
        if record["gate"] == "cz":
            key = tuple(sorted(record["qubits"]))
            lookup[key] = record["gate_error"]
    calibrations[backend_data["backend"]] = lookup

backends = load_fake_backends()
methods = [
    ("DIRTY_N_I15", "synth_mcx_n_dirty_i15"),
]

print("QS-SCO-028: PHYSICAL MAPPING PROOF")
print("QISKIT:", __import__("qiskit").__version__)

for backend_name, backend in backends.items():
    for width in (3, 6):
        for label, function_name in methods:

            print("\n" + "=" * 60)
            print("BACKEND:", backend_name)
            print("WIDTH:", width)
            print("METHOD:", label)

            function = getattr(mcx, function_name)
            circuit = function(width)

            compiled = compile_candidate(circuit, backend)

            layout = getattr(compiled, "layout", None)
            print("COMPILED QUBITS:", compiled.num_qubits)
            print("LAYOUT AVAILABLE:", layout is not None)

            if layout is not None:
                initial = getattr(layout, "initial_layout", None)
                final = getattr(layout, "final_layout", None)

                print("INITIAL LAYOUT AVAILABLE:", initial is not None)
                print("FINAL LAYOUT AVAILABLE:", final is not None)

                if initial is not None:
                    mapping = initial.get_virtual_bits()
                    print("LOGICAL TO PHYSICAL MAPPING:")
                    for virtual, physical in list(mapping.items())[:15]:
                        print(" ", str(virtual), "->", physical)

            cz_pairs = []

            for item in compiled.data:
                if item.operation.name == "cz":
                    pair = tuple(sorted(
                        compiled.find_bit(q).index
                        for q in item.qubits
                    ))
                    cz_pairs.append(pair)

            counts = Counter(cz_pairs)
            lookup = calibrations[backend_name]

            matched = []
            missing = []

            for pair, occurrences in counts.items():
                if pair in lookup:
                    matched.extend([lookup[pair]] * occurrences)
                else:
                    missing.append(pair)

            print("CZ OPERATIONS:", len(cz_pairs))
            print("UNIQUE PHYSICAL CZ EDGES:", len(counts))
            print("CALIBRATION MATCHES:", len(counts) - len(missing))
            print("UNMATCHED EDGES:", missing[:15])

            if matched:
                print("MEAN WEIGHTED CZ ERROR:", statistics.mean(matched))
                print("MAX CZ ERROR:", max(matched))
                print("SUMMED CZ ERROR:", sum(matched))

            print("PHYSICAL EDGE USAGE:")
            for pair, occurrences in counts.most_common(12):
                print(
                    pair,
                    "USES:", occurrences,
                    "CALIBRATION ERROR:", lookup.get(pair)
                )

            if missing:
                raise RuntimeError(
                    "Physical CZ calibration mapping incomplete."
                )

print("\nQS-SCO-028 COMPLETE")
print("BACKENDS TESTED:", len(backends))
print("WIDTHS TESTED: 2")
print("IBM HARDWARE JOBS: 0")
