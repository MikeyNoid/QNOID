import sys
import json
import statistics
import hashlib
from pathlib import Path
from collections import Counter
from datetime import datetime

ROOT = Path(r"C:\Users\Owner\QNOID_Research_Upload\research\smartselect_circuit_optimizer")
sys.path.insert(0, str(ROOT))

from backends.fake_backends import load_fake_backends

OUTPUT = Path(r"C:\Users\Owner\QNOID_Research_Upload\research\smartselect_circuit_optimizer\experiments\experiment_002_calibration")

def extract_parameter(record, parameter_name):
    for parameter in record.parameters:
        if getattr(parameter, "name", None) == parameter_name:
            return getattr(parameter, "value", None)
    return None

def extract_timestamp(record):
    dates = [
        getattr(parameter, "date", None)
        for parameter in record.parameters
        if getattr(parameter, "name", None) == "gate_error"
    ]
    return dates[0].isoformat() if dates and dates[0] else None

results = []

for backend_name, backend in load_fake_backends().items():

    print("\n" + "="*60)
    print("BACKEND:", backend_name)

    properties = backend.properties()

    if properties is None:
        raise RuntimeError("Backend properties unavailable.")

    extracted = []
    errors = []
    lengths = []
    missing = []
    crosscheck = Counter()

    for record in properties.gates:

        gate_type = getattr(record, "gate", None)

        if gate_type not in ("cz", "rzz"):
            continue

        qubits = list(record.qubits)
        error = extract_parameter(record, "gate_error")
        length = extract_parameter(record, "gate_length")

        if error is None:
            missing.append({
                "gate": gate_type,
                "qubits": qubits
            })
            continue

        error = float(error)

        if not 0 <= error <= 1:
            raise ValueError("Invalid gate error value.")

        entry = {
            "gate": gate_type,
            "qubits": qubits,
            "gate_error": error,
            "gate_length_ns": (
                float(length) if length is not None else None
            ),
            "timestamp": extract_timestamp(record)
        }

        extracted.append(entry)
        errors.append(error)

        if length is not None:
            lengths.append(float(length))

        # Cross-check using Qiskit's property lookup.
        try:
            check = properties.gate_error(gate_type, qubits)

            if check is not None:
                if abs(float(check) - error) < 1e-12:
                    crosscheck["matched"] += 1
                else:
                    crosscheck["different"] += 1
            else:
                crosscheck["unavailable"] += 1

        except Exception:
            crosscheck["unavailable"] += 1

    counts = Counter(item["gate"] for item in extracted)

    print("EXTRACTED CZ:", counts["cz"])
    print("EXTRACTED RZZ:", counts["rzz"])
    print("MISSING ERROR RECORDS:", len(missing))
    print("CROSSCHECK:", dict(crosscheck))

    for gate_type in ("cz", "rzz"):
        values = [
            item["gate_error"]
            for item in extracted
            if item["gate"] == gate_type
        ]

        if values:
            print("\nGATE:", gate_type)
            print("COUNT:", len(values))
            print("MIN ERROR:", min(values))
            print("MEAN ERROR:", statistics.mean(values))
            print("MAX ERROR:", max(values))

    readout = []

    for qubit in range(backend.num_qubits):
        try:
            value = properties.readout_error(qubit)
            if value is not None:
                readout.append(float(value))
        except Exception:
            pass

    print("\nREADOUT RECORDS:", len(readout))
    if readout:
        print("MEAN READOUT ERROR:", statistics.mean(readout))

    if missing:
        raise RuntimeError("Incomplete calibration extraction.")

    if counts["cz"] != 352 or counts["rzz"] != 352:
        raise RuntimeError("Unexpected gate record coverage.")

    results.append({
        "backend": backend_name,
        "physical_qubits": backend.num_qubits,
        "coupling_edges": len(backend.coupling_map.get_edges()),
        "gate_records": len(extracted),
        "gate_counts": dict(counts),
        "missing_records": len(missing),
        "crosscheck": dict(crosscheck),
        "readout_count": len(readout),
        "mean_readout_error": (
            statistics.mean(readout) if readout else None
        ),
        "gate_calibrations": extracted
    })

payload = {
    "experiment": "QS-SCO-005",
    "purpose": "Direct calibration extraction",
    "source": "Offline Qiskit fake backend properties",
    "hardware_jobs_submitted": 0,
    "results": results
}

output_file = OUTPUT / "calibration_results.json"

output_file.write_text(
    json.dumps(payload, indent=2),
    encoding="utf-8"
)

digest = hashlib.sha256(output_file.read_bytes()).hexdigest()

print("\n" + "="*60)
print("EXPERIMENT: QS-SCO-005")
print("BACKENDS VALIDATED:", len(results))
print("GATE RECORDS:", sum(x["gate_records"] for x in results))
print("CALIBRATION FILE:", output_file)
print("SHA256:", digest)
print("OVERALL: PASS")
