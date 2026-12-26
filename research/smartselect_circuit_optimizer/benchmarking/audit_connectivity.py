import json
from pathlib import Path

base = Path(r"C:\Users\Owner\QNOID_Research_Upload\research\smartselect_circuit_optimizer")

cal_path = base / "experiments/experiment_002_calibration/calibration_results.json"
bench_path = base / "experiments/experiment_003_mcx_hardware/benchmark_results.json"
selector_path = base / "experiments/experiment_003_mcx_hardware/selector_results.json"

cal = json.loads(cal_path.read_text(encoding="utf-8"))
bench = json.loads(bench_path.read_text(encoding="utf-8"))
selector = json.loads(selector_path.read_text(encoding="utf-8"))

def inspect(name, value):
    print("\n" + "=" * 60)
    print(name)
    print("TYPE:", type(value).__name__)

    if isinstance(value, dict):
        print("KEYS:", list(value.keys()))
        for key, item in list(value.items())[:12]:
            if isinstance(item, (dict, list)):
                print("FIELD:", key, "TYPE:", type(item).__name__, "SIZE:", len(item))
                if isinstance(item, list) and item:
                    print("FIRST RECORD:", repr(item[0])[:1200])
                elif isinstance(item, dict):
                    print("SAMPLE:", repr(dict(list(item.items())[:5]))[:1200])
            else:
                print("FIELD:", key, "VALUE:", repr(item)[:200])

    elif isinstance(value, list):
        print("LENGTH:", len(value))
        if value:
            print("FIRST RECORD:", repr(value[0])[:1600])

for backend in cal["results"]:
    print("\nBACKEND:", backend["backend"])
    print("PHYSICAL QUBITS:", backend["physical_qubits"])
    print("COUPLING EDGES:", backend["coupling_edges"])

    inspect("COUPLING EDGE RECORDS", backend.get("coupling_edges"))
    inspect("GATE CALIBRATIONS", backend.get("gate_calibrations"))

    if isinstance(backend.get("gate_calibrations"), list):
        records = backend["gate_calibrations"]
        for gate in ["cz", "rzz"]:
            matching = [
                r for r in records
                if isinstance(r, dict) and
                str(r.get("gate", r.get("name", ""))).lower() == gate
            ]
            print("GATE", gate.upper(), "MATCHING RECORDS:", len(matching))

print("\n" + "=" * 60)
print("COMPILED BENCHMARK CANDIDATES")
print("COUNT:", len(bench["results"]))
inspect("FIRST BENCHMARK CANDIDATE", bench["results"][0])

print("\n" + "=" * 60)
print("SELECTOR RESULT STRUCTURE")
inspect("FIRST SELECTOR GROUP", selector["results"][0])

print("\n" + "=" * 60)
print("MAPPING FEASIBILITY CHECK")

benchmark_fields = set(bench["results"][0])
mapping_terms = {"layout", "initial_layout", "physical_qubits", "qubit_mapping", "routing", "two_qubit_edges"}

print("BENCHMARK MAPPING FIELDS:", sorted(benchmark_fields & mapping_terms))
print("BENCHMARK HAS EXPLICIT PHYSICAL EDGE SEQUENCE:",
      any(k in benchmark_fields for k in ["physical_edges", "edge_sequence", "two_qubit_edges"]))

print("\nQS-SCO-026 AUDIT COMPLETE")
print("FILES MODIFIED: 0")
print("IBM JOBS SUBMITTED: 0")
