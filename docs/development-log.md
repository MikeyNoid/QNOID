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


### Legacy-005 — SmartSelect v0.1 automated validation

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


### Legacy-006 — Cross-processor validation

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


---

## 21 December 2026 - Day 2

### Experiment numbering clarification

The earlier single-basis SmartSelect v0.1 trials are
identified in this documentation as Legacy-005 and
Legacy-006 to distinguish them from the controlled
two-basis experimental series introduced today.

Original evidence files and identifiers remain unchanged.

### Existing evidence verification

- QNOID Verify synthetic self-tests: 16/16 passed.
- Offline verification checks: 8/8 passed.
- Live Parano1d verification checks: 15/15 passed.
- Deliberately modified Experiment 004 evidence rejected.
- Existing experimental fingerprints confirmed.

### SmartSelect v0.2

Introduced a controlled experimental methodology using
four physical qubit selection groups:

- Best calibration-ranked pair.
- Randomly selected comparison pair.
- Default transpiler-selected pair.
- Worst calibration-ranked pair.

Each group was measured in the X and Z bases using
1,000 shots per circuit.

Each experiment therefore contains eight circuits and
8,000 measurement outcomes.

The primary measurement is the two-basis witness score:

    S = <XX> + <ZZ>

The theoretical maximum is 2. Under trusted local
Pauli measurements, a score above 1 witnesses
entanglement.

Calibration rankings use a heuristic combining CZ gate
and readout errors. These scores are not probabilities.

### Experiment 005 - IBM Fez

- Execution software: SmartSelect v0.2
- IBM job ID: dckl9bm3bgfs73dqj2qg
- Default qubits: 0, 1
- Best qubits: 58, 71
- Random qubits: 105, 117
- Worst qubits: 72, 73
- Total shots: 8,000

The hardware job completed successfully, but automatic
JSON result storage encountered a NumPy boolean
serialisation error.

The completed job was retrieved without submitting
another hardware experiment.

Raw measurements were preserved, fingerprinted and
used to reconstruct the results.

SmartSelect v0.2.1 corrected the serialisation issue.

### SmartSelect v0.2.2

Introduced configurable experiment identifiers,
allowing subsequent experiments to generate separately
named evidence packages.

The original software versions were preserved.

### Experiment 006 - IBM Fez replication

- Software: SmartSelect v0.2.2
- IBM job ID: dckltqhkg2os73emj2qg
- Total shots: 8,000
- Randomisation seed: 5005

Repeated the controlled experiment using the same
processor and reported calibration rankings.

Automatic plan, job and results storage completed
successfully, including SHA-256 fingerprints.

### Experiment 007 - IBM Kingston

- Software: SmartSelect v0.2.2
- IBM job ID: dckm9ve3bgfs73dqki90
- Default qubits: 0, 1
- Best qubits: 148, 149
- Random qubits: 21, 36
- Worst qubits: 145, 146
- Total shots: 8,000
- Randomisation seed: 5005

The controlled methodology was transferred to a
second physical quantum processor.

### Consolidated controlled experimental results

| Metric | Exp. 005 | Exp. 006 | Exp. 007 |
|---|---:|---:|---:|
| Processor | Fez | Fez | Kingston |
| SmartSelect | 1.936 | 1.924 | 1.970 |
| Random | 1.888 | 1.862 | 1.942 |
| Default | 1.766 | 1.756 | 1.930 |
| Worst | 0.044 | 0.014 | -0.054 |
| Relative improvement | 9.63% | 9.57% | 2.07% |
| Shots | 8000 | 8000 | 8000 |

- Total measurements: 24,000.
- Physical quantum processors: 2.
- Mean observed relative improvement: 7.09%.
- Predicted calibration ranking reproduced: 3/3.
- Highest observed witness score: 1.970 out of 2.

The mean improvement is descriptive and unweighted.
It is not an estimate of general hardware performance.

### Confidence intervals

| Experiment | SmartSelect | Default |
|---|---|---|
| 005 | [1.890515, 1.966224] | [1.691133, 1.827356] |
| 006 | [1.875457, 1.957458] | [1.679394, 1.819192] |
| 007 | [1.935011, 1.989052] | [1.882946, 1.961884] |

Intervals combine exact 97.5% marginal binomial
intervals for the two measurement bases, providing
at least 95% joint coverage within each group under
the stated sampling assumptions.

These are group-level intervals, not direct
confidence intervals for differences between groups.

### QNOID Scientific Verifier v0.1.0

Developed a standalone scientific verification tool:

    qnoid_science_verify.py

Capabilities:

- SHA-256 results file integrity verification.
- Raw bitstring and measurement count consistency.
- Shot count validation.
- Independent recalculation of correlations.
- Witness score recalculation.
- Exact confidence interval recalculation.
- Entanglement witness classification checks.

No IBM credentials, blockchain connection or
additional quantum hardware execution are required.

### Scientific verifier validation

| Test | Result |
|---|---|
| Experiment 005 reconstructed evidence | PASS |
| Experiment 006 original evidence | PASS |
| Experiment 007 original evidence | PASS |
| Tampered score with original fingerprint | REJECTED |
| Tampered score with regenerated fingerprint | REJECTED |

All five planned tests passed.

The tampering tests changed the recorded SmartSelect
score from 1.970 to 1.990 in a separate test copy.

Original experimental evidence remained unchanged.

### Evidence preservation

All three controlled experiments and associated
software were uploaded to the private GitHub repository.

Downloaded repository archives were compared against
local files using SHA-256.

- Experiment 005 upload: 10/10 files matched.
- Experiment 006 upload: 7/7 files matched.
- Experiment 007 upload: 7/7 files matched.

### Limitations

- Findings remain preliminary.
- Fez experiments used the same reported calibration.
- Kingston superiority has not been statistically
  established by the current analysis.
- Earlier negative Kingston results remain preserved.
- One random comparison pair per experiment is
  insufficient to characterise random selection generally.
- Witness score is not equivalent to quantum state fidelity.
- Confidence intervals assume independent shots and
  trusted local Pauli measurements.
- The verifier cannot authenticate quantum hardware origin
  or detect all internally consistent fabricated datasets.
- Quantum computational advantage is not claimed.
- Experiments 005-007 are not yet anchored on Parano1d.

### Next development objectives

- Conduct Experiment 008 using fresh calibration data.
- Expand validation across processors and calibration cycles.
- Preserve reproducible reconstruction and tampering tests.
- Develop a standard multi-experiment evidence package.
- Prepare a consolidated scientific research report.
- Extend Parano1d blockchain verification to the new evidence.
- Develop the QNOID dashboard and hackathon demonstration.

### Development disclosure

All work documented on 21 December 2026 was conducted
before the January 2027 BEYONDQUANTUM hackathon build period.


## Day 2 continued - Phase 4 scientific verification

Date: 21 December 2026

### Automated baseline verification

Developed a reproducible 16-case automated testing suite
for Scientific Verifier v0.1.0.

All 16 tests passed in three consecutive executions.

The suite validates genuine experimental results,
cryptographic integrity, scientific calculations,
measurement consistency and rejection of manipulated data.

The test suite, clean execution report and corresponding
SHA-256 fingerprints were preserved on GitHub.

### Scientific Verifier v0.2.0

Developed an enhanced evidence bundle verifier covering:

- Independent SHA-256 verification of plan, job and results.
- Strict structural and numeric validation.
- Cross-file consistency.
- Calibration score validation.
- Circuit methodology checks.
- Independent scientific recalculation.

Initial testing identified an incorrect assumption
that every calibration entry represented a unique
physical qubit pair.

The recorded calibration contained 352 directional
entries representing 176 unique physical pairs.

The verifier correctly halted under its original rules,
but those rules did not reflect the SmartSelect
calibration representation.

This was a verifier implementation flaw, not evidence
of experimental data corruption.

Version v0.2.0 was retained for development transparency.

### Scientific Verifier v0.2.1

Corrected calibration handling to reproduce the original
SmartSelect physical-pair deduplication methodology.

Added deterministic replay of best, worst and seeded
random pair selection.

Verified the recorded default pair against the plan.

Experiments 006 and 007 passed enhanced verification,
covering 16,000 measurements and 704 calibration entries.

The default layout is not independently retranspiled.

### Scientific Verifier v0.2.2

Introduced unified standard and reconstruction modes.

Reconstruction verification supports Experiment 005,
whose original results serialization failed after
successful quantum hardware execution.

The enhanced verifier checks:

- Original plan, job, results and recovered raw fingerprints.
- Reconstruction source fingerprint commitments.
- Reconstruction metadata and job consistency.
- Raw circuit indices and recorded submission assignments.
- Raw and reconstructed counts and bitstrings.
- Recorded layouts and shot counts.
- Independent scientific calculation consistency.

All eight reconstructed circuits and 8,000 measurements
from Experiment 005 passed verification.

Standard mode regression tests for Experiments 006
and 007 also passed.

### Consolidated evidence verification

| Experiment | Processor | Mode | Measurements | Result |
|---|---|---|---:|---|
| 005 | IBM Fez | Reconstruction | 8,000 | PASS |
| 006 | IBM Fez | Standard | 8,000 | PASS |
| 007 | IBM Kingston | Standard | 8,000 | PASS |
| Total | Two processors | Both modes | 24,000 | PASS |

Validated 1,056 recorded calibration entries and all
12 recorded group selections across the three experiments.

### Expanded automated adversarial testing

Created tests/test_science_verify_v022.py.

| Test category | Passed |
|---|---:|
| Genuine evidence acceptance | 3/3 |
| Cryptographic integrity | 4/4 |
| Cross-file consistency | 3/3 |
| Calibration and selection methodology | 4/4 |
| Circuit methodology | 3/3 |
| Scientific consistency | 4/4 |
| Reconstruction consistency | 6/6 |
| Verification mode enforcement | 2/2 |
| Total | 29/29 |

The suite includes 26 invalid evidence scenarios.

Selected tampering tests regenerate SHA-256 fingerprints
to exercise deeper internal consistency checks rather
than relying exclusively on fingerprint mismatches.

All manipulated evidence is generated in temporary
directories.

Both executions confirmed that the original experimental
evidence and verifier remained unchanged.

| Execution | Tests passed | Duration |
|---|---:|---:|
| First | 29/29 | 72.756 seconds |
| Second | 29/29 | 72.776 seconds |

The second execution returned exit code 0.

The original 16-case suite and expanded 29-case suite
provide 45 passing test cases across two verifier versions,
with some overlapping coverage.

### Software and report fingerprints

Scientific Verifier v0.2.0:

    305cb005eba13fe2cb128a0d9ad4a89c1bbaac8433240593264a7bb3fb3eeeb1

Scientific Verifier v0.2.1:

    20c07a12f9df307b08b4cf71ed08b55ed793c5072bd0fdddeb33a66b701214b1

Scientific Verifier v0.2.2:

    8bd4bfc390ebff4bc5ecd601e6ecaed602ada52c398cd0f0744fe26d49f6d619

Expanded automated test suite:

    b201912bdf9b609983cfc65d62b96f4a2ef3f78b84adb655e736dd234cffbf70

Recorded test report:

    7fa3d3155652f10e42a301ff82d7d1d1ac48f40d65a1dbff689d28f5e2a16be4

### GitHub preservation

All three enhanced verifier versions, the expanded test
suite, execution report and associated fingerprints were
uploaded to the private QNOID repository.

A fresh repository archive was downloaded at 19:55:21
on 21 December 2026.

Repository verification confirmed:

- All 10 newly uploaded files matched local originals.
- All five associated SHA-256 fingerprints were valid.
- All four testing files were correctly placed.
- No misplaced root duplicates were present.
- Total repository file count: 57.

### Phase 4 limitations

Scientific Verifier v0.2.2 establishes local evidence
integrity and internal consistency.

It does not establish independently authenticated quantum
hardware provenance, full circuit equivalence, independent
default transpilation or resistance to all internally
consistent fabricated evidence.

The automated testing suites are not a comprehensive
security audit.

The controlled experimental findings remain preliminary.

Experiments 005-007 have not yet been anchored on Parano1d.

### Phase 4 technical milestone

The planned unified scientific verification and automated
testing implementation has been completed.

Final documentation preservation remains the closing
administrative milestone.

### Phase 5 planned objectives

- Experiment 008 using fresh calibration data.
- Additional quantum processor comparisons.
- Broader calibration-cycle validation.
- Expanded random selection controls.
- More rigorous comparative statistical analysis.
- Consolidated scientific research report.

Subsequent phases will extend blockchain evidence
integration and develop a user-friendly QNOID dashboard.

### Development disclosure

All work recorded in this section was conducted on
21 December 2026, before the January 2027 BEYONDQUANTUM
hackathon build period.

---

## 2026-12-21 - Phase 5 expanded research and preservation

### Experiment 008

Executed SmartSelect v0.2.2 on IBM Kingston following
a refreshed calibration retrieval.

Job: dckp4dhkg2os73emn4h0

Eight circuits, 8,000 measurements. SmartSelect achieved
1.944 versus default 1.916 and random control 1.920.
Worst-ranked control scored -0.032.

Relative improvement over default: approximately 1.46%.

Scientific verification passed. Six evidence files
were uploaded and their GitHub copies verified.

### SmartSelect and Scientific Verifier v0.3.0

Implemented multiple random controls, deterministic
sampling without replacement, submission order replay,
and independent recalculation of descriptive statistics.

SmartSelect self-tests: 13/13 passed.

Scientific Verifier v0.3.0 passed backwards compatibility
checks against Experiments 005-008.

### Experiment 009

Executed on IBM Kingston using seed 5005, five random
control pairs and 1,000 shots per circuit.

Job: dckphjss3rfc73bcl510

Sixteen circuits and 16,000 measurements.

SmartSelect: 1.940
Default: 1.874
Random mean: 1.8968
Random median: 1.902
Worst-ranked control: 0.018

SmartSelect exceeded all five observed random controls.
Relative improvements were approximately 3.52% over
default and 2.28% over random mean.

Verified 352 calibration entries, 176 unique physical
pairs, 173 random candidates, eight group selections,
submission order and all 11 random comparison statistics.

The default pair is recorded rather than independently
reproduced through fresh transpilation.

### Reproducible software testing

Preserved standalone synthetic integration and
adversarial testing scripts.

Verified 16,000 synthetic measurements separately
from genuine hardware measurements.

All 19 adversarial test cases passed: one valid
control and 18 deliberately corrupted evidence bundles.

All ten protected files remained unchanged.
Overall reproducibility validation passed.

The permanent report and both testing scripts were
preserved with SHA-256 fingerprints.

### GitHub preservation milestone

Uploaded eight core software and evidence files
and six testing files.

Verified the downloaded repository against the
previous backup and new local files:

- 14/14 new files matched.
- 63/63 previous files remained unchanged.
- 6/6 new SHA-256 sidecars verified.
- 77 repository files present.
- No unexpected additions, removals or modifications.

Verified backup: QNOID-main (12).zip

SHA-256:
71f709c515b2ca4fb9f85e950c198df4e93f1fe902c793f362880ed3df62b78f

### Outstanding work

Phase 5 remains open pending broader scientific
validation, comparative statistical analysis and
consolidated reporting.

Experiments 008 and 009 share calibration conditions.
Observed score differences are descriptive and should
not be presented as established general superiority.

Review local filesystem details in test reports before
public release. Preserve pre-hackathon development
history and confirm competition eligibility rules.

Unified blockchain anchoring remains planned for Phase 6.


## 22 December 2026 - Phase 5 statistical development

### Step 139: comparative statistical analysis

Completed statistical analysis of Experiments 005-009
using previously preserved hardware measurements.

Development activities:

- Reverified five experimental evidence bundles.
- Recalculated 24 witness scores and sampling variances.
- Implemented 15 comparative statistical tests.
- Applied separate Holm multiple-comparison corrections.
- Preserved the original statistical prototype.
- Created QNOID Statistical Analysis v0.1.0.
- Generated a structured statistical report.
- Independently reproduced calculations from bitstrings.
- Verified 105 numerical comparison fields.
- Completed 14 adversarial test cases successfully.
- Reproduced both saved statistical testing programs.
- Preserved a permanent testing report.
- Confirmed all 48 protected files remained unchanged.
- Created six SHA-256 fingerprint sidecars.
- Uploaded and verified all 12 new repository files.

### Findings

Four of five default comparisons and three of ten
exploratory random comparisons remained significant
after their respective Holm corrections.

All five selected-pair versus default differences were
positive in the observed data.

Mean relative default improvement was approximately 5.25%.

Experiment 008 remained statistically inconclusive.

### Preservation checkpoint

QNOID-main (14).zip:

- Repository files: 89.
- Previous files unchanged: 77/77.
- New files verified: 12/12.
- New fingerprint sidecars verified: 6/6.
- Archive size: 392404 bytes.
- Archive SHA-256:
  2a2694337daec057eb403c1cbc4be8f709322db3d95eacb12e1394eb54917fd4

This checkpoint precedes the associated documentation update.

### Scientific safeguards

The analysis is retrospective and uses approximate
normal tests with unadjusted comparative confidence
intervals and separate Holm correction families.

Independent numerical reproduction is not independent
scientific replication or authentication of hardware origin.

Hardware drift, shared calibration conditions and
measurement dependence remain limitations.

Statistical report completeness, duplicate entries and
aggregate summary manipulation require further checks.

No additional IBM hardware jobs were submitted.

The original eight-phase roadmap remains unchanged.
Phase 5 remains in progress.

This work is pre-hackathon development and must be
disclosed appropriately when assessing submission eligibility.


## 22 December 2026 - Consolidated statistical verifier checkpoint

### Steps 140A-140G

The historical statistical report for Experiments 005-009 was
independently examined and subjected to structural, metadata,
numerical, reproducibility and adversarial verification.

Development work included:

- Independent recalculation from preserved measurement bitstrings.
- Exact report, experiment, group and comparison identity validation.
- Strict JSON parsing, including duplicate keys and non-finite numbers.
- Verification of scientific methodology and limitation metadata.
- A trusted manifest derived from the pinned 89-file repository checkpoint.
- Consolidation of verification components into version 0.2.0.
- Historical and candidate verification modes.
- Preservation of original development prototypes and test sources.
- A portable 40-case integrated regression suite.
- Extension to a 60-case integrated regression suite.
- Final integrity audit and machine-readable release inventory.

### Recorded results

Both standalone verification modes passed against the genuine report.

The consolidated verifier independently checked 48,000 measurements,
24 experimental groups, five relative improvements, 15 statistical
comparisons, 105 comparison numerical values and six summary fields.

Four of five default comparisons and three of ten exploratory random
comparisons were statistically significant in the positive direction
after their respective Holm corrections.

The mean relative default improvement was approximately 5.24985 percent.

The integrated regression suite passed 60/60 cases, comprising six
accepted valid controls and 54 correctly rejected invalid cases.
The 60 cases include the original 40 and must not be counted twice.

Coordinated evidence, report and manifest modifications were rejected
under the pinned trust model. Valid candidate reports with equivalent
formatting or reordered records were accepted.

### Integrity and preservation

The final staging audit verified 36 files and 18 fingerprint sidecars.
A subsequent release inventory and its sidecar brought the planned
repository additions to 38 files.

The original 89 repository files remained unchanged throughout these
validation and inventory steps.

Integrated verifier SHA-256:

`e488b3d19f13e2aa848897311d9beae1135dc6e489c0f952bdf6bc31af83d803`

Trusted manifest SHA-256:

`5cf37a4a5ee447d81ec1a22fd84ee3c10f05cef38885b41aa269be83270a47c2`

Extended regression suite SHA-256:

`385682c224c778c9ca7c4e14e075495e9f8768519cafd924f068530a2f55f1d6`

Release inventory SHA-256:

`f37a5a855cf15f40a1dd2634f512d436af69addc9e462be12106da9322983173`

No additional IBM hardware jobs were submitted during these local
statistical validation steps.

### Status and limitations

The recorded validation is local and is not independent peer review
or comprehensive security certification.

Independent IBM provenance authentication and cross-platform execution
remain outstanding. The statistical assumptions and limitations
documented for the historical report remain applicable.

This checkpoint was developed before the planned hackathon build period.
Pre-hackathon development must be disclosed.

Phase 5 remains in progress. The next planned quantum hardware
experiment is Experiment 010, following repository checkpoint
preservation and verification.

The original eight-phase roadmap remains unchanged.


---

## 2026-12-22 - Experiment 010 checkpoint (Step 141)

Phase 5: Expanded quantum research.

### Preparation and execution

- Verified the existing SmartSelect and scientific verifier.
- Previewed fresh IBM Fez calibration data.
- Confirmed materially changed calibration values.
- Selected [142, 143] as the best-ranked physical pair.
- Preserved the local pre-execution protocol before submission.
- Used seed 5010 and five random control pairs.
- Submitted 16 circuits with 1000 shots per circuit.
- Hardware job: dcldpe4s3rfc73bdje40.
- Hardware execution completed with exit code 0.

### Scientific verification

Scientific verifier v0.3.0 confirmed:

- Eight of eight qubit selection replays.
- Submission order replay.
- 352 calibration entries and 176 unique physical pairs.
- 173 eligible random candidates.
- All 16000 measurements.
- Eight witness scores and eleven random-control statistics.
- Local integrity and internal scientific consistency.

### Statistical findings

Best witness score: 1.948.
Default witness score: 1.832.
Random control mean: 1.8124.

Primary comparison:

- Absolute improvement: 0.1160
- Relative improvement: 6.331878%
- Holm-adjusted p: 1.804838222588e-08

Secondary comparison:

- Absolute improvement: 0.1356
- Relative improvement: 7.481792%
- Holm-adjusted p: 9.068364894217e-25

Both pre-specified comparisons were statistically
supported under the recorded approximate normal model.

### Validation and source preservation

Step 141D.1 independently calculated scores, sampling
variances, confidence intervals and Holm-adjusted p-values.

Step 141D.2 reproduced the calculations using NumPy
and SciPy, passing all 16 numerical cross-checks.

Step 141D.3 recovered the original analysis source from
PowerShell history entry 175 and preserved its fingerprint.

Step 141D.4 executed the analysis in an isolated temporary
directory. Only the working-directory guard was adapted.
The four analysis functions remained unchanged.
All non-timestamp report fields matched exactly.
Timestamp-normalized report bytes and SHA-256 matched.

Step 141E.1 verified all 127 previous repository files
and all 12 new experiment evidence/source files.

Step 141E.2 recovered the original reproducibility test
from PowerShell history entry 193 and preserved its
307-line Python source and fingerprint.

Recovered source files use normalized LF line endings
with the PowerShell wrappers removed.

### Evidence fingerprints

Pre-execution protocol:
`25aa9bd80a8e61a9ff0e68bdd1a5937bbc65fcba0be959603d55ee7e1e9cccaf`

Experimental results:
`5bf6c69efc10c8a03e77a88bf25fe2f3098420f186b6d845b0f4fd1edf935032`

Statistical report:
`ae7f03c605d30eb5774f5c5e71792c2bc7f4a902522685ce00e416f8783bc831`

Original statistical analysis:
`c9009ddadc3c05175747777632822f5d88549ab70409b63e1bb731837eb71848`

Original reproducibility test:
`c6229777cc9d1f440841c0456b8e1e7037d0a1c268c55c17113eec055685aa7e`

### Checkpoint status

The controlled dataset now contains 64000 locally
verified measurements across six experiments.

The historical statistical report remains unchanged.
No new hardware jobs were submitted during verification.

The local pre-execution timestamp is not independently
authenticated. Statistical inference remains conditional
on the sampling model and sampled control pairs.
Independent IBM provenance is not established.

Experiment 010 blockchain anchoring remains pending.
Phase 5 remains in progress. The eight-phase roadmap
is unchanged.

This checkpoint records development before the
January 2027 hackathon build period.


### 2026-12-22: Experiment 010 protocol compliance closeout

Checkpoints 141E.5A through 141E.5D.2:

- Inspected the complete pre-execution protocol and
  executed evidence structures.
- Verified eight protected input fingerprints.
- Confirmed all eight recorded calibration group pairs
  and ranking scores matched the executed plan.
- Confirmed exact coverage of 16 circuits and 16,000
  measurements, including raw bitstring/count consistency.
- Confirmed both planned statistical comparisons and
  their pre-specified decision rules.
- Confirmed the recorded local chronology.
- Preserved all eight original protocol limitations.
- Preserved the original compliance verification source
  from PowerShell history entry 226.
- Validated the preserved source syntax and SHA-256
  fingerprint.
- Executed the preserved standalone compliance source.

The standalone scientific test returned exit code 0.
However, the initial outer verification wrapper returned
exit code 1 because it incorrectly required a calibration
summary marker to occur only once throughout the output.

The repeated marker was legitimate. The wrapper was
recovered from PowerShell history entry 243 and corrected
in memory by restricting marker uniqueness checks to
the final summary section.

Original wrapper SHA-256:

f019b35e155d9c6483e83135e84f8dd2fca8cf6c44206077f574426cc07c6a39

Corrected wrapper SHA-256:

9f67d1f05df56ed3e528bf4d502ed898974412590080477fb0ae26428a23ec17

Exactly one targeted source replacement was applied.
Unrelated wrapper source and strict marker validation
were preserved. All 12 final summary markers passed.

All 143 protected repository files remained unchanged.
The verified GitHub archive remained unchanged.
Both the standalone test and corrected wrapper returned
exit code 0. No additional hardware jobs were submitted
by these verification procedures.

The correction was applied in memory; the outer wrapper
is not included as a standalone repository artifact.

The original compliance source and its sidecar are
prepared for the next GitHub checkpoint.

Local protocol compliance is not independent
preregistration or authentication of IBM provenance.

The historical Experiments 005-009 statistical report
remains unchanged. The original eight-phase roadmap
remains unchanged, with Phase 5 in progress.


## 2026-12-22 - Experiment 011 research and verification

### Hardware execution

Experiment 011 was conducted on IBM Kingston using SmartSelect
v0.3.0, seed 5011, five random controls, two measurement bases
and 1000 shots per circuit.

IBM job ID: dclegr1kg2os73ennv1g.

The calibration preview differed from the historical Kingston
calibration used in Experiments 008 and 009.

| Group | Historical ranking score | Current ranking score |
| --- | ---: | ---: |
| Best | 0.009996580563099627 | 0.006389876119795995 |
| Default | 0.025764195516292304 | 0.029505047714927624 |
| Worst | 1.5029296875 | 1.4984130859375 |

The selected best physical pair changed from [88, 89] to
[148, 149]. All eight planned groups and sixteen submission
positions matched the recorded pre-execution preview.

The ranking score is a heuristic, not an error probability.

### Local chronology

- Protocol: 2026-12-22T21:13:31.964214+00:00
- Calibration: 2026-12-22T21:14:45.003976+00:00
- Results: 2026-12-22T21:16:48.849538+00:00
- Statistical report: 2026-12-22T21:24:44.043562+00:00

Local chronology is not independent preregistration.

### Statistical analysis

The standard-library calculation and separate NumPy/SciPy
implementation agreed on all sixteen numerical cross-checks
and both planned statistical decisions.

Best versus default:
- Difference: 0.034
- Relative improvement: 1.7671517671517687%
- Holm-adjusted p: approximately 0.025722115188278
- Statistical support: true

Best versus sampled random mean:
- Difference: 0.5856
- Relative improvement: approximately 42.6697755756339%
- Holm-adjusted p: approximately 3.498515323813e-305
- Statistical support: true

The second comparison is conditional on the sampled controls.
The random median was 1.848, compared with the mean of 1.3724.
All five random controls, including poor performers, were retained.

The statistical report SHA-256 is:

8c8da0beeac3ee38e3ac27b33c1174c9b4ab907bdeb515c9a6563eeeb78fa2e4

### Transparent verification correction

The initial Step 142C.1 inventory check stopped with an
unexpected-inventory error because the wrapper incorrectly
assumed that three automatically generated SHA-256 sidecars
would not already exist.

The subsequent read-only investigation identified the three
expected sidecars. The corrected verification retained and
validated the complete eight-file initial evidence inventory,
including the original sidecar bytes.

The initial failure was a verification-wrapper inventory
assumption, not a demonstrated evidence-integrity failure.
No additional hardware execution was required.

### Original source preservation and standalone compliance

The original statistical analysis was preserved from
PowerShell history entry 291.

The original compliance test was preserved from PowerShell
history entry 311, with all four original functions retained.
The extracted source uses LF line endings.

Compliance source SHA-256:

ce7f1dae7d4070da24173f8ed3299bf6321df58e2bab94526252d76d66081db3

Step 142E.4 executed the saved compliance test directly,
without source adaptations.

Verified:
- Historical repository files: 143/143
- Experiment 011 files: 14/14
- SHA-256 sidecars: 7/7
- Expected standalone summary markers: 16/16
- Calibration preview groups: 8/8
- Historical calibration score changes: 3/3
- Submission order and physical layouts: 16/16 each
- Raw measurements: 16000
- Statistical decision rules: 2/2
- Protocol limitations: 11/11
- Execution policies: 9/9
- Protected project files unchanged: 157/157

Standalone and outer Python exit codes were both zero.
No additional hardware jobs were submitted by the test.

### Scientific boundaries

The experiment uses a two-basis entanglement witness, not
full state tomography or a direct state-fidelity measurement.

Distinct physical pairs can share individual qubits.
Random-control inference is conditional on sampled pairs.
Hardware drift and systematic dependence are not fully modelled.
Confidence intervals are unadjusted and Holm correction covers
only the two pre-specified comparisons.

Local evidence cannot authenticate IBM provenance, independently
establish preregistration, or prove the absence of undisclosed jobs.

Statistical reproduction is not independent hardware replication.

### Release status

Experiment 011 research and local verification are complete.
Documentation staging, GitHub release verification and final
local synchronisation remain pending at this checkpoint.

The historical statistical report and Experiment 010 report
remain unchanged. Unified blockchain anchoring remains Phase 6.

The original eight-phase roadmap remains unchanged.


## Experiment 011 - Historical reproducibility closeout

Date: 2026-12-22 UTC.

The original Step 142D.4 reproducibility test was initially
executed successfully but was omitted from the first
Experiment 011 GitHub evidence release.

The original test was subsequently recovered from PowerShell
history, preserved as a 484-line Python source file and
fingerprinted without changing its statistical logic.

An attempted execution against the updated repository
encountered a historical document compatibility mismatch.
Investigation confirmed that the three affected documents
contained legitimate append-only updates.

Step 142E.6C.2 reconstructed the historical environment
using 143 files from trusted archive 18 and twelve original
Experiment 011 evidence files from trusted archive 19.

The outer working-directory safeguard was adapted in memory.
The original test functions remained unchanged (2/2).
The nested analysis independently applied its original
working-directory adaptation, retaining all four statistical
functions unchanged (4/4).

Historical execution results:

- Trusted archives verified: 2/2.
- Historical snapshot files verified: 155/155.
- Historical summary checks: 21/21.
- Recorded measurements reproduced: 16,000.
- Measurement circuits reproduced: 16/16.
- Group scores and variances reproduced: 8/8 each.
- Numerical cross-checks: 16/16.
- Statistical decisions reproduced: 2/2.
- Exact non-timestamp report fields: 16/16.
- Timestamp-normalised report byte match: PASS.
- Historical snapshot unchanged: 155/155.
- Live protected files unchanged: 159/159.
- Trusted archives unchanged: 2/2.
- Temporary directories removed successfully.
- New permanent files created during reproduction: zero.
- New quantum hardware jobs submitted: zero.
- Historical subprocess and outer Python exit codes: zero.

The reproduced report creation timestamp was
2026-12-22T21:56:29.906571+00:00.

Its raw SHA-256 was:

`68fcb30d825091f55281fd83c9acffb82cfdbb13ab2458e0c8a85cc1d86bd62f`

Its timestamp-normalised SHA-256 matched the original:

`8c8da0beeac3ee38e3ac27b33c1174c9b4ab907bdeb515c9a6563eeeb78fa2e4`

The original test, statistical analysis source, reports and
hardware evidence remain unchanged.

This is a documented computational reproduction, not
independent hardware replication or third-party certification.

Supplementary GitHub release and final repository
synchronisation remain pending at this checkpoint.

---

## 2026-12-24 - SmartSelect v0.4.0 - Pre-Experiment 012 Checkpoint

### Development milestone

Completed the offline implementation and validation of the
three-qubit GHZ scientific planning, evidence verification,
submission and recovery pathways.

### Completed work

- Calibration-aware connected-chain ranking.
- Nine-group, five-setting experimental design.
- Fixed physical layouts and measurement observable validation.
- Deterministic selection and submission seeds.
- Exact QPY artifact preservation and semantic verification.
- Canonical JSON evidence and independent trust references.
- Explicit submission confirmation and calibration revalidation.
- Session-bound intent, job and results evidence.
- Duplicate submission and uncertain retry safeguards.
- Existing-job recovery without automatic resubmission.
- Operational CLI with separate preview, submission and recovery.
- Pinned software inventory and package version verification.

### Validation checkpoints

| Step | Outcome |
|---|---|
| 143A.3G.8S | Final controller behavioural regression passed |
| 143A.3G.9C.1 | Corrected CLI and argument regression passed |
| 143A.3G.9D | CLI behavioural regression passed |
| 143A.3G.10A | Seven consolidated regression suites passed |
| 143A.3G.10B.1 | Integrated scientific pathway regression passed |
| 143A.3G.11A | GitHub checkpoint inventory audit passed |
| 143A.3G.11B.1 | Verified GitHub upload package prepared |

### Development defects and corrections

The initial CLI inventory implementation contained an escaping
defect affecting its fingerprint sidecar calculation. The failed
files were preserved separately, and the corrected implementation
passed inventory and argument regression tests.

An artificial backend fixture initially defined a read-only name
property incompatible with the parent Qiskit backend constructor.
The fixture was corrected and the integrated scientific regression
subsequently passed.

The initial upload package preparation assumed a standard Windows
Desktop directory. This dependency was removed, and the corrected
package was independently verified.

### Checkpoint inventory

- Python sources: 42.
- SHA-256 sidecars: 42.
- Verified software files: 84.
- Consolidated regression suites: 7/7.
- Consolidated rejection checks: 185/185.
- Integrated scientific rejection checks: 5/5.
- Integrated artificial measurements: 45,000/45,000.
- Independent synthetic fidelity expectations: 9/9.
- Real hardware jobs submitted: 0.

Checkpoint manifest SHA-256:

`0957a576fc43bbc951d2f025e1c81aaea3a0478a5daf0bec2684aa9c7438164a`

The historical source archive remains preserved locally pending
publication review. A preliminary sensitive-content scan found
no configured credential patterns, but this does not constitute
a comprehensive security or privacy audit.

### Next steps

Complete the GitHub preservation checkpoint, verify the uploaded
software against the local fingerprints, and prepare the live
IBM Fez calibration preview.

Hardware submission requires separate explicit approval.
Experiment 012 results and subsequent blockchain evidence
anchoring remain pending.

No scientific conclusions about Experiment 012 hardware
performance are claimed at this checkpoint.

## 2026-12-24 - SmartSelect v0.4.0 SDK recovery

Checkpoint: Steps 143A.3G.13B through 143A.3G.13G.5.

### Incident

The initial hardware submission attempt failed during
Executor Sampler construction because the legacy
SamplerOptions class was incompatible with the installed
qiskit-ibm-runtime 0.53.0 Executor Sampler interface.

No hardware job was submitted during the failed attempt.
The original preview and empty execution state were
preserved.

### Controlled correction

One SDK import was corrected in the session-record module.
Its fingerprint sidecar, software inventory, inventory
sidecar, CLI inventory references and CLI sidecar were
updated as a controlled six-file correction.

The actual SDK constructor was validated offline before
and after applying the permanent correction.

### Historical regression recovery

Historical tests depended on the earlier 159-file GitHub
snapshot, including historical documentation fingerprints.

The operational 84-file inventory did not contain every
historical testing dependency.

An isolated reconstruction combined:

- 159 historical repository files.
- 84 operational software files.
- 38 additional historical regression files.
- 2 historical foundation files.
- 34 historical source archive files.

Total: 317 files.

All seven consolidated regression suites passed, including
185 rejection tests. All 317 isolated dependencies
remained unchanged.

Regression execution time: 33.59 seconds.

### Engineering lessons

- Exercise actual installed SDK constructors offline.
- Trace transitive fingerprint dependencies.
- Validate corrections in fresh Python processes.
- Separate historical test environments from current
  documentation.
- Audit complete regression dependency inventories.
- Preserve failed-attempt evidence and original backups.
- Require fresh preview evidence and renewed authorization
  following software changes.

Python-level network guards were active during regression.
These guards are not an operating-system network sandbox.

No hardware jobs were submitted during regression.
Live execution and recovery remain to be demonstrated.


## 2026-12-24 - Experiment 012 hardware and engineering validation

Checkpoint: Steps 143A.3G.14 through 143A.3G.29.

### Hardware execution and recovery

Experiment 012 completed on IBM Fez using the corrected
SmartSelect v0.4.0 operational pathway.

The experiment comprised nine groups, five settings per
group, 45 circuits and 45,000 raw measurements.

The existing-job recovery pathway retrieved the completed
results without submitting another hardware job.

Original results SHA-256:

`9ec52158e9556248a0cef91a0c32646a311d6bc7fe27049a7b7d3980e8f0a51f`

### Independent scientific reconstruction

All 45 measurement records and 45,000 raw bitstrings
were independently validated.

Success counts were reconstructed from the intended
positive-GHZ measurement rules.

Group fidelities and variance estimates were independently
recomputed. Exact binomial confidence intervals were
independently reconstructed through binomial tail inversion
rather than relying solely on the operational beta-quantile
implementation.

The best group achieved 0.95425 fidelity, compared with
0.89750 for default, 0.94125 for native, 0.88495 for the
random mean and 0.17375 for the worst group.

The simultaneous comparison intervals excluded zero for
best versus random mean and best versus worst, but not
best versus default or best versus native.

Eight of nine groups met the conservative GHZ fidelity
entanglement criterion.

### Evidence association and preservation

All 45 result indices were reconciled with the original
submission records, measurement settings and binary
circuit fingerprints.

The original random_01 through random_05 labels were
mapped through the existing compatibility adapter to
random01 through random05.

Twenty-five adapted labels and twenty unchanged labels
were verified.

All 55 original experiment evidence files and all 84
original operational software files were preserved.

A separate local preservation archive contains these
139 files and an authenticated inventory manifest.

Preservation archive SHA-256:

`1ca5a2a3bcb57880a8f7f97d26207a8d31364f3d3b91f2a34c01bd3664dabb7a`

This archive is a local preservation artifact, not an
independent off-device backup or blockchain commitment.

### Engineering amendment register

The following ten milestones were addressed:

| ID | Engineering issue | Resolution |
| --- | --- | --- |
| AM01 | Empty IBM API token | Permanent rejection regression |
| AM02 | Executor Sampler options compatibility | Actual SDK regression for existing correction |
| AM03 | Mock-only coverage risk | Installed SDK constructor validation |
| AM04 | Explicit zero-count outcomes | Actual measurement validator regression |
| AM05 | Transitive fingerprint dependencies | Read-only AST dependency analysis |
| AM06 | Windows path assumptions | Portable path resolver and regression |
| AM07 | Historical archive dependencies | Authenticated fixtures and restricted replay |
| AM08 | Original versus adapted group labels | Original evidence compatibility regression |
| AM09 | Historical execution safeguards | Restricted Python audit-hook guard |
| AM10 | SDK initialization activity | Explicit local probe classification |

The zero-count and group-label incidents occurred during
independent verification. They did not require changes
to the original hardware results or existing correct
operational validators.

The engineering programme retained the corrected original
operational software rather than unnecessarily rewriting
historical implementations.

### Staging and fingerprint dependency analysis

An isolated 377-file baseline was established.

Historical archives 15, 18 and 20 were authenticated.
Archives 18 and 20 supplied 302 historical profile files.

The final staged inventory contained 403 authenticated
files, including 26 additive amendment files.

The dependency scan parsed 116 Python sources, identified
347 known fingerprint occurrences, 19 unresolved static
occurrences and 13 split-literal occurrences.

The unresolved occurrences were classified in the earlier
audit as blockchain, synthetic or historical/scientific
references rather than assumed to be missing current files.

Seven historical noncanonical sidecars were preserved
without line-ending normalization.

All five simulated transitive-impact checks passed.

### Controlled promotion

Step 143A.3G.26 installed all 26 amendment files using
exclusive creation and verification.

No original files were overwritten.

Post-promotion verification authenticated 403 live files,
including all 377 original baseline files.

Promotion receipt SHA-256:

`58c4a82bb923005e85eb3073fa45435c7b5177b03397691625fb9fde810637c3`

The receipt records the promotion checkpoint and is not
retroactively rewritten to represent later validation.

### Post-promotion regression

Step 143A.3G.27 completed all eight amendment regression
processes.

The regression programme included actual SDK constructor
validation, empty-token rejection, historical archive
authentication, restricted execution, fingerprint
dependency analysis and replay of all 45,000 original
measurements.

The preserved GHZ methodology test was successfully
replayed in an isolated historical environment.

One Windows symbolic-link test was skipped because of
insufficient privileges. Separate junction tests passed.

All 403 authenticated live files, 403 staged files and
302 historical profile files remained unchanged.

No additional hardware jobs were requested during the
amendment regression programme.

### Engineering lessons

- Derive inventory counts from authenticated manifests.
- Validate fingerprint syntax before comparing hashes.
- Avoid manual transcription of trusted fingerprints.
- Exercise actual installed SDK interfaces offline.
- Accept legitimate zero-count measurement entries.
- Preserve original labels and validate explicit mappings.
- Account for adjacent Python string literals in hash scans.
- Separate historical environments from evolving documents.
- Distinguish blocked local initialization probes from
  attempted external network connections.
- Preserve original evidence and use additive corrections
  where appropriate.

### Outstanding work and limitations

Historical execution currently supports the preserved GHZ
methodology replay only.

Some regression modules require authenticated external
fixtures. Python-level execution restrictions do not
constitute an operating-system sandbox.

Static fingerprint dependency analysis does not establish
complete dynamic dependency coverage and does not perform
automatic fingerprint updates.

Experiment 012 blockchain anchoring, publication review
and GitHub synchronisation remain pending.

The original Phase 5 roadmap is retained, including the
planned QuantumShield research module.


<!-- QNOID_DECEMBER_2026_RESEARCH_UPDATE_V100 -->

## 2026-12-25 - SmartSelect replication and research extensions

### Completed work

- Native Selection Audit research assessment preserved.
- Extended Calibration Collector v0.1.0 research assessment
  and selected software preserved.
- Five-run statistical protocol committed before R2.
- Experiment 012-R2 executed on IBM Fez.
- R2 results recovered without additional submission.
- R2 scientific statistics independently recalculated
  using binomial tail inversion.
- R2 hardware evidence and assessment preserved.
- R2 historical command sources recovered and archived.
- Engineering amendments AM15-AM18 documented.
- Versioned research snapshot prepared and verified.

### Scientific progress

Three completed runs comprise 135,000 measurements
across 135 circuits.

| Run | SmartSelect | Default | Native Qiskit | Random mean | Worst |
| --- | ---: | ---: | ---: | ---: | ---: |
| 012 | 95.425% | 89.750% | 94.125% | 88.495% | 17.375% |
| 012-R1 | 94.100% | 89.150% | 94.350% | 92.770% | 18.625% |
| 012-R2 | 95.025% | 89.650% | 94.275% | 87.560% | 19.175% |
| Mean | 94.850% | 89.517% | 94.250% | 89.608% | 18.392% |


R2 independent verification reported:

- 45,000 of 45,000 measurement bitstrings validated.
- 45 of 45 binomial intervals reconstructed.
- 90 binomial tail equations checked.
- Nine group fidelity assessments verified.
- Four comparison intervals verified.

These checks establish consistency of the preserved
scientific calculations, not independent authentication
of hardware origin.

### Engineering amendments

- AM15: Interactive authentication input isolation.
- AM16: Schema-first evidence interpretation.
- AM17: Production interface contract verification.
- AM18: Native Windows PowerShell argument isolation.

Corrective validation results are recorded as reported.
Complete AM18 historical source preservation remains
outstanding.

### Repository preparation

The local research snapshot contains 61 files and
59 manifest payload commitments.

Research snapshot manifest SHA-256:

`f26d6cb5720837bd505dc69353782b10d76117e01e917c7896454d974495501d`

The original 38-file staging package remains preserved.

The R2 assessment derivative excludes the private job
identifier. Original scientific evidence remains unchanged.

The original 403-file protected project inventory
was verified before preparing this documentation update.

### Outstanding limitations

- Experiments R3 and R4 remain pending.
- Five-run consolidated statistical analysis is incomplete.
- ECC runtime dependency closure and cross-platform
  portability remain unverified.
- Complete historical execution transcripts are unavailable
  in the current research snapshot.
- Full privacy clearance and repository history review
  remain outstanding.
- Encrypted off-device preservation remains outstanding.
- No new blockchain anchor is claimed for this update.

No SmartSelect algorithm or statistical protocol changes
were made during research snapshot preparation.


---

## 26 December 2026 - QNOID Dashboard and Scientific Publication Framework

### Development milestone

QNOID established a modular local dashboard using React,
TypeScript and Vite.

The dashboard provides a shared presentation framework for
scientific research, quantum computing applications and
verifiable evidence.

The original eight-phase QNOID roadmap remains unchanged.

### Approved six-product architecture

| Product | Purpose |
| --- | --- |
| QNOID Random | Quantum randomness applications |
| QNOID Lab | Scientific experiments and verification |
| QNOID Optimise | Quantum-assisted optimisation |
| QNOID Shield | Quantum security and experimental quantum intelligence |
| QNOID Compute | Future quantum computing services |
| QNOID SmartSelect | Calibration-aware quantum hardware selection |

The product portfolio distinguishes established research,
experimental development and planned capabilities.

QuantumShield remains the underlying cryptographic
research engine within QNOID Shield.

QSmartSelect is the upgraded Heron-native hardware
selection engine within QNOID SmartSelect.

The original SmartSelect implementation and historical
scientific evidence remain preserved.

### Dashboard engineering

- Modular product navigation.
- Responsive desktop and mobile interfaces.
- Independent QNOID visual identity.
- Parano1d-inspired colour palette.
- Animated homepage background.
- Scientific Research Library.
- Shared evidence infrastructure presentation.
- Original scientific document downloads.
- Interactive scientific analysis.
- Scientific terminology definitions.
- Responsive publication navigation.

The evidence infrastructure illustrates the relationship
between IBM Quantum experiments, QNOID scientific
evidence, SHA-256 fingerprints and Parano1d anchoring.

The interface does not establish live service integration
or blockchain authentication.

### Dual-layer scientific communication standard

QNOID adopted a mandatory dual-layer communication
standard for scientific experiments, individual tests,
research findings and scientific analyses.

Each publication should provide both rigorous scientific
explanations and accessible plain-language explanations.

Both layers must communicate the same evidence,
limitations, uncertainty and conclusions.

The standard applies to:

- Research objectives.
- Methodology.
- Results.
- Scientific analysis.
- Limitations.
- Conclusions.
- Evidence verification.

Interactive graphs, terminology definitions, diagrams,
mathematical explanations and original evidence should
be included where appropriate.

Historical scientific evidence must not be rewritten
to accommodate presentation changes.

### Scientific publication framework v1.0

The framework was approved at STEP 010C.14.

A reference snapshot containing 37 verified files was
preserved at:

dashboard/baseline/scientific-framework-v1.0

Framework manifest SHA-256:

9c26015c92ef0887d2776527324aa3c3234476ead3c01bc5640fc6a54982a086

Framework approval document SHA-256:

6eab3cf0385d878e98df8c0d50ef72ca2736f080ebbf86c15324b6bfcdb39b13

Both fingerprints were reconfirmed during STEP 010E.1A.

The snapshot is a controlled reference baseline rather
than physically immutable storage.

### Experiment 012 scientific publication

Calibration-aware quantum hardware selection was
integrated as the first scientific publication.

The publication presents five independent IBM Fez
hardware replications, R1 through R5.

- Replications: 5
- Circuits: 225
- Measurements: 225,000
- Fidelity records: 45
- Comparison records: 20
- Evidence records: 15

The separate original Experiment 012 hardware run
is excluded from this five-replication dataset.

Mean fidelity across the five replications:

| Selection group | Mean fidelity |
| --- | --- |
| Best | 94.515% |
| Native | 94.635% |
| Default | 89.735% |
| Random controls | 88.798% |
| Worst | 16.990% |

The best-versus-worst comparison was significant
in all five individual replications.

Best-versus-default and best-versus-native comparisons
were not significant in the individual replications.

Best-versus-random-mean was significant in R2 only.

No pooled statistical significance or universal
hardware performance claim is made.

The publication includes interactive fidelity graphs,
replication selection, confidence intervals, trend
analysis, comparison plots and evidence provenance.

Reported evidence verification:

- Original research files: 3/3 MATCH.
- Dashboard publication copies: 3/3 MATCH.
- Browser downloads: 3/3 MATCH.
- Combined fingerprint verification: 9/9 MATCH.

The comparison file download predates the latest
framework build. Production-hosted download testing
remains outstanding.

### QuantumShield comparative blockchain security

The comparative blockchain security baseline was
integrated into QNOID Shield and the Research Library.

The publication covers Ethereum, Solana and Parano1d.

It preserves the original research index and comparative
baseline report, including historical research identifiers.

The publication includes:

- Comparative cryptographic architecture.
- Quantum threat models.
- Research methodology.
- Four research hypotheses.
- Scientific limitations.
- Historical migration context.
- Ten original reference links.
- Scientific terminology.
- Original research document downloads.

The publication is classified as initial research.

External references were not independently reverified
during dashboard integration.

Historical research identifier differences require
separate reconciliation.

No new hardware measurements were performed for
this comparative publication.

No overall quantum-security superiority is established.

Reported browser acceptance: 16/16 PASS.

STEP 010D.6 evidence verification:

- Original research documents: 2/2 MATCH.
- Dashboard publication copies: 2/2 MATCH.
- Browser downloads: 2/2 MATCH.
- Combined fingerprint verification: 6/6 MATCH.
- File size verification: 6/6 MATCH.
- Downloaded evidence: 8,594 bytes.

### Approved research maturity presentation

At STEP 010D.5D, QNOID approved enhanced scientific
research status indicators.

Completed research:

- Mint-green visual presentation.
- Prominent completed research label.
- Descriptive validation subtitle.

Initial research:

- Lavender visual presentation.
- Initial research only label.
- Further investigation required subtitle.

Status descriptions must reflect the actual evidence
and scientific maturity of each publication.

Completed research does not imply independent peer
review or universal scientific validity.

Reported visual acceptance: 4/4 PASS.

### Dashboard acceptance and security

Reported real-device mobile acceptance:

- Navigation: 7/7 PASS.
- Mobile menu behaviour: 5/5 PASS.
- Scientific interface: 11/11 PASS.
- Total mobile acceptance: 23/23 PASS.

Temporary local-network access was removed after testing.

The temporary firewall rule was removed, the original
Public network profile restored, and the development
server returned to the loopback interface.

Latest reported dashboard software validation:

- Lint: zero warnings and zero errors.
- Production build: PASS.
- Transformed modules: 47.

### Preservation and publication governance

The GitHub repository MikeyNoid/QNOID was confirmed
public by the repository owner.

The repository screenshot showed the main branch,
81 commits and abbreviated latest commit a2cb32e.

Dashboard source publication remains subject to
explicit public-release approval.

Local dashboard development is not equivalent to
public deployment.

Credentials, sensitive information, third-party
branding and unpublished research must be reviewed
before any public release.

Existing repository history and historical scientific
evidence must be preserved.

### Development checkpoint

Last completed dashboard development checkpoint:

STEP 010D.6 - QuantumShield download integrity PASS.

Dashboard development is paused by user instruction.

Next dashboard development checkpoint:

STEP 010D.7A - Ethereum signature security research
retrieval and subsequent publication integration.

No new scientific experiments are required merely
to integrate preserved research into the dashboard.

Current preservation objective:

- Update development documentation.
- Create a consolidated local dashboard backup.
- Review the proposed public-release inventory.
- Obtain explicit approval before GitHub publication.
- Verify local and remote preservation.

This entry records reported local validation results.
It does not claim independent scientific replication,
live blockchain authentication or production deployment.


## 2026-12-27 - Scientific Evidence Series and public website preparation

- Registered qnoid.org for two years with automatic renewal.
- Enabled registrar account two-factor authentication and registrar lock.
- Configured authoritative DNS and verified domain ownership with GitHub.
- User confirmed permission for Parano1d branding.
- Created the QNOID Scientific Evidence Series collection on Parano1d.
- Collection creation confirmed at block 431432.
- Minted QNOID 001 - Experiment 012 R1-R5, collection serial 1.
- NFT confirmation block: 431488.
- Preserved evidence commitment, original artwork and wallet receipts.
- Verified 19 committed evidence payload files.
- Preserved a separate 28-file local NFT archive.
- Integrated the NFT evidence into the scientific publication dashboard.
- Established a permanent production publication route.
- Local production HTTP verification: 5/5 matched.
- Desktop visual inspection completed.
- Dashboard lint and production build passed.
- Clarified that automated QNOID blockchain verification remains planned.

### Blockchain provenance

Collection ID:

`14570e7c7bae7a3e1d50475946e62e046478e0055e4989d828987d8f65f7cfae`

NFT transaction:

`1841770c8b5c3053211cd8c42662c4a3da3671ebbfbb00fd1c39958413dccec8`

Evidence commitment SHA-256:

`4a6fd7a5e566bfe66bdb8f5ed5e8edce2cdbe313631b2031a1c20d77a5032013`

Anchor record SHA-256:

`3f98f3c4a321d4fd65dbe74490966c406b2c9fd82bb0673fb87c2157b1de4ad4`

Permanent publication address:

https://qnoid.org/research/experiment-012-r1-r5

Wallet confirmation and receipt verification were reported as successful.
Independent automated verification within QNOID remains planned.
Blockchain anchoring commits to evidence integrity, not scientific
correctness or independently authenticated quantum hardware origin.

### Outstanding work

- Public-domain website deployment and HTTPS validation.
- Production-hosted browser download testing.
- Mobile acceptance testing for the new NFT evidence panel.
- Independent blockchain verification integration.
- Off-device evidence preservation.
- Resume QuantumShield publication development at STEP 010D.7A.

No original scientific evidence was modified and no additional
quantum hardware jobs were requested.

## 27 December 2026 - Universal evidence verification checkpoint

### Completed dashboard development

- Published-source Software Library and automatic publication counts.
- Three complete research evidence packages and SHA-256 sidecars.
- Preservation of all 53 original NFT-committed evidence files.
- Physical hardware, mathematical simulation and theoretical labels.
- Universal Back to Top navigation.
- Shared fingerprint panels and copy controls.
- Single-action public verification with binary verdicts.
- Hypothetical evidence tampering examples.

### Engineering validation

The universal verification engine recorded 10/10 passing automated
acceptance tests and checked 71 genuine archive members.

The approved final local production build passed.

The final visual design was approved. Experiment 012 one-click
browser verification demonstrated 25/25 matching package files
and 19/19 matching NFT-committed files.

### Preservation and limitations

Original research, NFT commitments and scientific artwork were not
modified. No additional hardware jobs or NFT minting were performed.

Independent blockchain authentication remains unimplemented.

### Next steps

Complete public deployment acceptance, then develop and validate the
standalone Universal Evidence Verification Software v1.0.0.

The original eight-phase roadmap remains unchanged.

See [Universal Evidence Verification](UNIVERSAL_EVIDENCE_VERIFICATION.md).
