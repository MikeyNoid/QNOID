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


---

## 20 December 2026 — Parano1d Blockchain Integration

### Milestone: Blockchain-backed experiment verification

QNOID successfully established communication with a local
Parano1d node and committed the fingerprint of a quantum
computing experiment to the blockchain using a native NFT.

### Experiment 004

- Quantum processor: IBM Fez
- Default qubits: 0, 1
- SmartSelect qubits: 58, 71
- Shots per circuit: 1,000
- Default matching measurements: 68.1%
- SmartSelect matching measurements: 97.8%
- Improvement: 29.7 percentage points

### Blockchain record

- Network: Parano1d mainnet
- NFT: QNOID Experiment 004
- NFT serial: 1
- Preparation block: 413941
- Mint confirmation block: 413946
- Total network fees: 0.018800 NOID

Mint transaction ID:

e1ab6215a6e7f4937fb243f1819a41d383ebbb1d245a3d365797998bd8551f3b

Collection ID:

347f68bd9f404f32308cb32e78294f3c9a7913d54b6acc71a6efcb0f83f2fa98

### Cryptographic fingerprints

Experiment SHA-256:

c954a33b950114e2c29d42cded1691be844a9822ce307c6854e6de0840ee529b

Parano1d metadata BLAKE3 commitment:

c9338118347438ede87acb102a35f7d865834a7767e0952d43216391b6438280

### Verification results

- [x] Experiment SHA-256 matches the NFT metadata
- [x] Calculated BLAKE3 metadata commitment matches
- [x] Portable blockchain receipt exported
- [x] Merkle proof valid
- [x] Canonical blockchain inclusion verified
- [x] Transaction confirmed
- [x] NFT metadata, collection ID and serial authenticated
- [x] Complete experiment-to-blockchain data linkage verified

Verification was performed using the local Parano1d node
and independently calculated cryptographic fingerprints.

### Preserved evidence

- [Experiment data](../experiment_004.json)
- [Original NFT metadata](../experiment_004_metadata_original.json)
- [Blockchain receipt](../experiment_004_mint_receipt.hex)
- [Certificate image](../experiment_004_certificate.png)

### Limitations

The blockchain commitment verifies data integrity and
inclusion in the canonical chain at the time of verification.
It does not independently certify the quantum origin or
scientific accuracy of the experiment.

SmartSelect remains an experimental qubit-selection
heuristic. Quantum advantage has not been demonstrated.

### Next milestone

Develop QNOID Verify v0.1 to automate cryptographic
experiment verification and detect modified evidence files.


---

## 20 December 2026 — QNOID Verify v0.1.0

### Milestone: Automated experiment verification

QNOID Verify v0.1.0 was developed and successfully tested
against the original Experiment 004 evidence and a live
local Parano1d node.

### Application capabilities

- SHA-256 experiment data verification
- BLAKE3 NFT metadata verification
- Certificate image integrity verification
- Canonical NFT metadata validation
- Portable blockchain receipt verification
- Merkle proof validation
- Canonical chain inclusion verification
- Authenticated transaction and NFT identity verification
- Automated tamper detection
- JSON verification report generation

### Software testing

- Synthetic self-tests: 16/16 passed
- Live verification checks: 15/15 passed
- Original experiment result: VERIFIED

### Tamper detection experiment

A separate copy of Experiment 004 was deliberately modified.

The original measurement counts were changed as follows:

- Outcome 00: 412 to 413
- Outcome 10: 85 to 84
- Total measurements remained unchanged at 1,000.

The original research data was preserved without modification.

QNOID Verify successfully detected the altered data.

Results:

- Experiment SHA-256 verification: FAILED
- Experiment fingerprint in NFT metadata: FAILED
- Remaining 13 verification checks: PASSED
- Overall verification result: FAILED (expected)

This demonstrates that valid blockchain evidence cannot
authenticate experiment data that has been altered after
its cryptographic commitment.

### Published development files

- [QNOID Verify application](../qnoid_verify.py)
- [Successful verification report](../experiment_004_verification_report.json)
- [Tamper detection report](../experiment_004_tamper_test_report.json)

### Security and limitations

QNOID Verify operates without wallet keys, IBM credentials
or blockchain transaction submission.

Verification uses the local Parano1d node and requires
no additional NOID fees.

Version 0.1.0 is configured specifically for Experiment 004.
It verifies data integrity and authenticated blockchain
inclusion, not independent quantum hardware provenance.

### Next development objectives

- Support multiple experiments
- Develop a standard QNOID evidence package
- Automate generation of verification reports
- Develop a graphical user interface
- Prepare a reproducible demonstration
