# QNOID

### Harnessing quantum computing for the Parano1d ecosystem

## Overview

QNOID is an experimental research and development project exploring the integration of genuine quantum computing hardware with the Parano1d blockchain.

## Proposed services

- QNOID Random — Quantum-generated randomness.
- QNOID Lab — Quantum experiments and data verification.
- QNOID Optimise — Quantum-assisted optimisation.
- QNOID Shield — Experimental quantum machine learning.
- QNOID Compute — Future quantum computing services.
- QNOID SmartSelect — Calibration-aware quantum hardware selection.
  
## Development log

### 20 December 2026 — Project initiated

- Established the Python development environment.
- Installed Qiskit 2.6.3 and IBM Quantum Runtime 0.53.0.
- Successfully connected to IBM Quantum hardware.
- Completed a simulated quantum experiment.
- Completed a physical quantum experiment using IBM Fez.

### Initial experimental results

| Platform | Measurements | Zeros | Ones |
|---|---:|---:|---:|
| Local simulation | 1000 | 494 | 506 |
| IBM Fez | 1000 | 492 | 508 |


## QNOID SmartSelect v0.1

SmartSelect is an experimental calibration-aware qubit
selection tool that analyses IBM Quantum hardware to
identify promising physical qubit pairs.

### Features

- Automatic hardware calibration analysis.
- Physical qubit ranking and selection.
- Preview mode without submitting quantum jobs.
- Automated comparison of default and selected circuits.
- Experimental data storage in JSON format.
- SHA-256 data integrity fingerprinting.

### Initial hardware results

| Test | Default matching rate | SmartSelect matching rate |
|---|---:|---:|
| Experiment 004 | 68.1% | 97.8% |
| Experiment 005 | 71.3% | 98.8% |

The automated validation achieved a 95.8% reduction
in mismatched measurements on IBM Fez.

These preliminary results require further validation
across different processors and calibration cycles.

### Usage

Install the dependencies:

    pip install qiskit qiskit-ibm-runtime

Preview qubit selection:

    python smartselect.py

Execute a hardware experiment:

    python smartselect.py --run

An IBM Quantum account and API key are required.

### Research documentation

See the [development log](docs/development-log.md)
for experimental results, methodology and limitations.



## Roadmap

- [x] Establish quantum computing environment
- [x] Execute first simulated experiment
- [x] Execute first real quantum experiment
- [ ] Establish quantum data storage and verification
- [ ] Complete quantum entanglement experiment
- [ ] Develop reusable quantum computing tools
- [ ] Investigate Parano1d integration
- [ ] Develop a public-facing dashboard

## Project status

Early-stage experimental research.

Blockchain integration, independent verification of quantum origin and commercial permissions remain under investigation. No quantum performance advantage is currently claimed.


## Blockchain Integration

QNOID has successfully demonstrated blockchain-backed
integrity verification of quantum experiment data on the
Parano1d mainnet.

### First verified experiment commitment

| Property | Result |
|---|---|
| Experiment | QNOID-004 |
| Quantum processor | IBM Fez |
| Default matching measurements | 68.1% |
| SmartSelect matching measurements | 97.8% |
| Blockchain | Parano1d |
| Confirmation block | 413946 |
| Verification | Passed |
| Total network fees | 0.0188 NOID |

![QNOID Experiment 004](experiment_004_certificate.png)

### Verification architecture

IBM Quantum Hardware
→ Experiment Data
→ SHA-256 Fingerprint
→ NFT Metadata
→ BLAKE3 Commitment
→ Parano1d Blockchain Receipt

The complete cryptographic linkage was successfully
verified on 20 December 2026.

This establishes data integrity, not independent
authentication of quantum hardware provenance.

### Evidence

- [Original experiment](experiment_004.json)
- [NFT metadata](experiment_004_metadata_original.json)
- [Blockchain receipt](experiment_004_mint_receipt.hex)
- [Development log](docs/development-log.md)

## QNOID Verify v0.1.0

**Status: Operational**

QNOID Verify is a standalone Python application that
authenticates experiment data against cryptographic
commitments and confirmed Parano1d blockchain receipts.

### Validation results

| Test | Result |
|---|---|
| Automated self-tests | 16/16 passed |
| Live Experiment 004 verification | 15/15 passed |
| Original experiment data | VERIFIED |
| Deliberately modified experiment data | REJECTED |
| Additional blockchain fees | 0 NOID |

### Run the verifier

Dependencies:

- Python 3.10 or later
- blake3==1.0.12
- A synced local Parano1d node for blockchain verification

Run the self-tests:

```bash
python qnoid_verify.py --self-test
```

Verify Experiment 004:

```bash
python qnoid_verify.py
```

### Verification evidence

- [Source code](qnoid_verify.py)
- [Successful verification report](experiment_004_verification_report.json)
- [Tamper detection report](experiment_004_tamper_test_report.json)

QNOID Verify v0.1.0 currently supports Experiment 004.
The application verifies data integrity and blockchain
inclusion without requiring wallet keys or submitting
transactions. It does not independently authenticate
quantum hardware provenance.

## Founder

MikeyNoid
