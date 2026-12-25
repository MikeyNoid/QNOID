# QNOID December 2026 Research Update

## Status

Research snapshot v1.0.0, prepared during Phase 5 of QNOID.

This package preserves selected research documents and software
without modifying the SmartSelect v0.4.0 algorithm or the
committed five-run statistical protocol.

## SmartSelect replication programme

Three of five planned IBM Fez experiments have been completed.

- Experiment 012: 45,000 measurements.
- Experiment 012-R1: 45,000 measurements.
- Experiment 012-R2: 45,000 measurements.
- Experiment 012-R3: pending.
- Experiment 012-R4: pending.

Total completed measurements: 135,000 of 225,000.

| Run | SmartSelect | Default | Native Qiskit | Random mean | Worst |
| --- | ---: | ---: | ---: | ---: | ---: |
| 012 | 95.425% | 89.750% | 94.125% | 88.495% | 17.375% |
| 012-R1 | 94.100% | 89.150% | 94.350% | 92.770% | 18.625% |
| 012-R2 | 95.025% | 89.650% | 94.275% | 87.560% | 19.175% |

The reported figures are GHZ fidelity estimates.

SmartSelect exceeded the default point estimate in all three
completed runs. Superiority over default or native Qiskit
has not yet been statistically established.

The statistical protocol was committed after the first two
runs. It is partially prospective, not fully preregistered.

## Native Selection Audit

The audit examines selected Qiskit layout-selection mechanisms
and compares historical calibration scores with measured
GHZ fidelity. It does not establish superiority over all
Qiskit selection methods.

## Extended Calibration Collector

ECC v0.1.0 is a research software snapshot.

The included Python modules, specification, engineering
amendment and regression assessment preserve selected
development artifacts.

The original development environment used:

- Python 3.14.11
- Qiskit 2.6.3
- Qiskit IBM Runtime 0.53.0
- NumPy 2.5.5
- SciPy 1.18.1

These versions describe the observed environment, not a
fully validated portable dependency lock.

Static imports and syntax have been checked. Runtime
dependency closure and cross-platform portability have
not been established.

The software retains historical integrity dependencies,
including references to the protected project inventory
and the Native Selection Audit. The protected inventory
is not included in this snapshot.

Original software sidecars are preserved separately.
Do not bypass integrity checks or authentication safeguards
to run this snapshot.

The complete historical regression transcripts and private
live calibration evidence are not included.

## Engineering amendments

AM13 and AM15-AM18 document engineering lessons and
corrective procedures. Historical validation results are
reported with their original limitations.

## Evidence and privacy

The R2 assessment is a derivative with its private job
identifier removed. Its remaining scientific fields are
preserved.

Private hardware archives, authentication credentials
and private historical command archives are excluded.

SHA-256 commitments support byte-integrity verification.
They do not independently establish scientific correctness,
hardware origin or the time of evidence creation.

Privacy screening is heuristic. This package is not a
declaration of full public-release clearance.

No new blockchain anchor is claimed for this snapshot.
