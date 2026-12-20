# QNOID Development Log

## 20 December 2026 — Day 1

### Experiment 001 — Simulated superposition

- Platform: Local Qiskit simulator
- Measurements: 1,000
- Results: 494 zeros, 506 ones

### Experiment 002 — Physical quantum superposition

- Processor: IBM Fez
- Measurements: 1,000
- Results: 492 zeros, 508 ones
- Experimental data saved as experiment_002.json
- SHA-256 fingerprint generated

### Experiment 003 — Bell state preparation

A two-qubit Bell circuit was constructed and tested on both an ideal simulator and IBM Fez.

| Outcome | Simulation | IBM Fez |
|---|---:|---:|
| 00 | 483 | 447 |
| 01 | 0 | 233 |
| 10 | 0 | 72 |
| 11 | 517 | 248 |

Matching measurements:

- Simulation: 100%
- IBM Fez: 69.5%

The physical experiment used qubits 0 and 1. The observed mismatch rate prompted further hardware calibration analysis.

### Experiment 004 — Calibration-aware qubit selection

Introduced an experimental feature named QNOID SmartSelect.

Available two-qubit connections were ranked using a combined score derived from measurement and CZ gate calibration errors.

Selected physical qubits: 58 and 71.

Both circuits were submitted within the same quantum job.

| Metric | Original | Optimised |
|---|---:|---:|
| Physical qubits | 0, 1 | 58, 71 |
| Measurements | 1000 | 1000 |
| Matching measurements | 681 | 978 |
| Mismatched measurements | 319 | 22 |
| Matching rate | 68.1% | 97.8% |
| Mismatch rate | 31.9% | 2.2% |

### Observed improvement

- Matching rate improvement: 29.7 percentage points
- Relative reduction in mismatches: 93.1%

The results support further investigation of calibration-aware qubit selection.

### Data integrity

Experiment records saved locally:

- experiment_002.json
- experiment_003.json
- experiment_004.json

SHA-256 fingerprints were generated for each record.

### Limitations

- Results require replication.
- Measurement correlations alone do not prove entanglement.
- Calibration-aware qubit selection is an established technique.
- File fingerprints establish data integrity, not independent proof of quantum origin.
- Parano1d integration remains pending.

### Next objectives

- Build a reusable SmartSelect Python module.
- Conduct additional validation experiments.
- Develop quantum experiment verification tools.
- Investigate Parano1d data commitments and receipts.
- Develop the QNOID dashboard.

### Development disclosure

All work documented here was conducted before the January 2027 BEYONDQUANTUM hackathon build period.


### Experiment 005 — SmartSelect v0.1 automated validation

Successfully executed the standalone QNOID SmartSelect
application using IBM Fez.

- Default qubits: 0 and 1
- Selected qubits: 58 and 71
- Default matching rate: 71.3%
- SmartSelect matching rate: 98.8%
- Improvement: 27.5 percentage points
- Relative mismatch reduction: 95.8%

Automated hardware selection, circuit execution, result
retrieval, JSON storage and SHA-256 fingerprinting all
completed successfully.

Further validation across different processors and
calibration cycles is required.


### Experiment 006 — Cross-processor validation

- Processor: IBM Kingston
- Default qubits: 0, 1
- SmartSelect qubits: 88, 89
- Default matching rate: 98.1%
- SmartSelect matching rate: 98.0%
- Difference: -0.1 percentage points

SmartSelect successfully adapted to a different quantum
processor, although the selected pair did not outperform
the default layout in this trial.

The difference is small and consistent with normal
sampling variation. Further testing is required.

This demonstrates that calibration-aware selection does
not guarantee improved experimental results.
