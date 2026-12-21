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
| Legacy-005 | 71.3% | 98.8% |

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
- [x] Establish quantum data storage and verification
- [x] Complete initial entanglement witness experiments
- [x] Develop initial reusable quantum computing tools
- [x] Demonstrate initial Parano1d integration
- [ ] Develop a public-facing dashboard

## Project status

Early-stage experimental research.

Initial blockchain integration and scientific evidence verification have been demonstrated. Independent quantum hardware provenance, broader scientific validation and commercial permissions remain under investigation. No quantum computational advantage is claimed.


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


## SmartSelect v0.2.2

**Status: Experimental prototype validated in three controlled trials**

SmartSelect now supports controlled comparisons between
four physical qubit selection strategies:

- Best calibration-ranked pair.
- Random comparison pair.
- Default transpiler-selected pair.
- Worst calibration-ranked pair.

Each group is measured in both the X and Z bases.

The two-basis witness score is:

    S = <XX> + <ZZ>

The theoretical maximum is 2. Under trusted local
Pauli measurements, scores above 1 witness entanglement.

### Controlled hardware results - 21 December 2026

| Experiment | Processor | SmartSelect | Random | Default | Worst | Relative improvement |
|---|---|---:|---:|---:|---:|---:|
| 005 | IBM Fez | 1.936 | 1.888 | 1.766 | 0.044 | +9.63% |
| 006 | IBM Fez | 1.924 | 1.862 | 1.756 | 0.014 | +9.57% |
| 007 | IBM Kingston | 1.970 | 1.942 | 1.930 | -0.054 | +2.07% |

### Research milestones

- Three controlled quantum hardware experiments.
- Two physical IBM quantum processors.
- 24,000 saved measurement outcomes.
- 24 measurement circuits.
- Predicted calibration rankings reproduced in all three trials.
- Mean observed relative improvement: 7.09%.
- Highest observed witness score: 1.970 out of 2.

The mean improvement is an unweighted descriptive
summary of these three experiments, not a general
performance guarantee.

Earlier single-basis experiments 005 and 006 are
identified in the documentation as Legacy-005 and
Legacy-006 to avoid numbering ambiguity.

The earlier Kingston trial produced a negative result:
98.0% matching measurements with SmartSelect versus
98.1% with default selection.

This result remains part of the research record.

### Run SmartSelect v0.2.2

Tested dependency versions:

    pip install qiskit==2.6.3 qiskit-ibm-runtime==0.53.0 numpy==2.5.5 scipy==1.18.1

Preview a new experiment without submitting a hardware job:

    python smartselect_v022.py --experiment 008 --backend ibm_fez --shots 1000 --seed 5005

Execute a hardware experiment:

    python smartselect_v022.py --experiment 008 --backend ibm_fez --shots 1000 --seed 5005 --run

An IBM Quantum account and API key are required.

Use a new experiment identifier for each new experiment.
The example above does not indicate that Experiment 008
has already been performed.

## QNOID Scientific Verifier v0.1.0

**Status: All five initial validation tests passed**

The scientific verifier independently recalculates
reported scientific metrics from saved measurement data.

### Verification capabilities

- SHA-256 results file fingerprint verification.
- Raw bitstring and count consistency.
- Measurement count validation.
- X and Z correlation recalculation.
- Two-basis witness score recalculation.
- Exact confidence interval recalculation.
- Entanglement witness classification validation.

### Validation results

| Test | Result |
|---|---|
| Experiment 005 reconstructed evidence | PASS |
| Experiment 006 original evidence | PASS |
| Experiment 007 original evidence | PASS |
| Tampered evidence with original fingerprint | REJECTED |
| Tampered evidence with regenerated fingerprint | REJECTED |

All 24,000 saved measurements passed the applicable
integrity and calculation consistency checks.

### Run the scientific verifier

Install SciPy:

    pip install scipy==1.18.1

Verify Experiment 005:

    python qnoid_science_verify.py experiment_005_reconstructed_results.json

Verify Experiment 006:

    python qnoid_science_verify.py experiment_006_results_20261221T171624254685Z.json

Verify Experiment 007:

    python qnoid_science_verify.py experiment_007_results_20261221T174218577103Z.json

The corresponding SHA-256 file must be present.

No IBM API key, quantum hardware execution, wallet
credentials or blockchain connection is required.

### Evidence and source code

- [SmartSelect v0.2.2](smartselect_v022.py)
- [Scientific verifier](qnoid_science_verify.py)
- [Experiment 005 reconstructed results](experiment_005_reconstructed_results.json)
- [Experiment 005 recovered raw data](experiment_005_recovered_raw.json)
- [Experiment 006 results](experiment_006_results_20261221T171624254685Z.json)
- [Experiment 007 results](experiment_007_results_20261221T174218577103Z.json)
- [Full development log](docs/development-log.md)

## QNOID verification architecture

QNOID currently comprises three complementary tools:

| Component | Purpose |
|---|---|
| SmartSelect | Calibration-aware qubit selection and evidence generation |
| Scientific Verifier | Local integrity and scientific calculation consistency |
| QNOID Verify | Cryptographic commitments and Parano1d blockchain inclusion |

Blockchain-backed verification has been demonstrated
for Experiment 004.

Experiments 005-007 have passed local scientific
verification but have not yet been anchored on Parano1d.

## Scientific limitations

- Results remain preliminary.
- The two Fez trials used the same reported calibration.
- Statistical superiority on Kingston has not been
  established by the current analysis.
- Group confidence intervals are not direct confidence
  intervals for differences between selection strategies.
- Witness scores are not quantum state fidelity.
- Calibration-aware qubit selection is an established
  technique, not a claim of novel quantum physics.
- Scientific verification cannot authenticate hardware
  origin or detect all internally consistent fabrication.
- Blockchain commitments establish evidence integrity
  and inclusion, not scientific correctness.
- Quantum computational advantage is not claimed.

## Next development milestones

- [ ] Experiment 008 using fresh calibration data.
- [ ] Broader cross-processor validation.
- [ ] Reproducible automated scientific verifier tests.
- [ ] Standard multi-experiment evidence packages.
- [ ] Consolidated scientific research report.
- [ ] Blockchain anchoring of controlled experiments.
- [ ] Public-facing QNOID dashboard.
- [ ] Reproducible hackathon demonstration.

## Development disclosure

The research and software documented through
21 December 2026 were developed before the January
2027 BEYONDQUANTUM hackathon build period.

## Founder

MikeyNoid

