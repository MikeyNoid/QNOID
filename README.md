# QNOID

### Harnessing quantum computing for the Parano1d ecosystem

## Overview

QNOID is an experimental research and development project exploring the integration of genuine quantum computing hardware with the Parano1d blockchain.

## Parano1d research and infrastructure

QNOID also conducts independent research and preserves blockchain data specifically for the Parano1d ecosystem.

- [Parano1d’s first machine-checked ownership proofs](research/parano1d/ownership-proofs/README.md) — independent formal verification (QNOID-LEAN-001).
- [Parano1d Research & Infrastructure dashboard](https://qnoid.org/parano1d/) — Permanode, QNOID Trace and community research requests.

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

## Unified Scientific Verifier v0.2.2

Phase 4 introduces a unified evidence bundle verifier:

[qnoid_science_verify_v022.py](qnoid_science_verify_v022.py)

The verifier supports both original experimental results
and reconstructed experimental evidence.

### Verification capabilities

- SHA-256 integrity checks across evidence files.
- Structural validation and strict numeric checks.
- Cross-file plan and job consistency.
- Calibration score recalculation.
- Deterministic best, worst and seeded random selection replay.
- Physical qubit pair deduplication.
- Circuit layout, gate and assignment consistency checks.
- Raw measurement and bitstring consistency.
- Independent correlation and witness score recalculation.
- Exact confidence interval recalculation.
- Reconstruction source fingerprint validation.
- Raw-to-reconstructed measurement consistency.

### Standard verification

From the repository root, using an environment with
the required Python dependencies installed:

```powershell
python qnoid_science_verify_v022.py `
    --plan experiment_007_plan_20261221T174218577103Z.json `
    --job experiment_007_job_20261221T174218577103Z.json `
    --results experiment_007_results_20261221T174218577103Z.json
```

### Reconstruction verification

```powershell
python qnoid_science_verify_v022.py `
    --plan experiment_005_plan_20261221T163244584214Z.json `
    --job experiment_005_job_20261221T163244584214Z.json `
    --results experiment_005_reconstructed_results.json `
    --raw experiment_005_recovered_raw.json
```

All corresponding SHA-256 files must be present.

Verification requires no IBM API key, additional quantum
hardware execution, wallet credentials or blockchain
connection.

### Verified experimental evidence

| Experiment | Processor | Mode | Measurements | Result |
|---|---|---|---:|---|
| 005 | IBM Fez | Reconstruction | 8,000 | PASS |
| 006 | IBM Fez | Standard | 8,000 | PASS |
| 007 | IBM Kingston | Standard | 8,000 | PASS |
| Total | Two processors | Both modes | 24,000 | PASS |

The verifier validated 1,056 recorded calibration entries
and reproduced all 12 recorded group selections across
the three experiments. Default layouts are checked against
the recorded plan rather than independently retranspiled.

### Automated adversarial testing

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

All 29 tests passed in two consecutive executions:

- First execution: 72.756 seconds.
- Second execution: 72.776 seconds.
- Second execution exit code: 0.
- Original evidence and verifier preserved in both runs.

The earlier v0.1.0 test suite passed all 16 tests
in three consecutive executions.

Across both verifier versions, 45 test cases have
passed, with some overlapping test coverage.

### Testing resources

- [Testing instructions](tests/README.md)
- [Expanded automated test suite](tests/test_science_verify_v022.py)
- [Recorded test report](tests/science_verify_test_report_v022.txt)
- [Test report fingerprint](tests/science_verify_test_report_v022.sha256)
- [Unified verifier fingerprint](qnoid_science_verify_v022.sha256)

Earlier verifier versions are retained for transparent
development history. Version v0.2.2 is the recommended
version for controlled Experiments 005-007.

### Verification scope and limitations

The verifier establishes local cryptographic integrity
and internal evidence consistency.

It does not independently authenticate quantum hardware
origin, establish full circuit equivalence, reproduce
default transpilation or detect all internally consistent
fabricated evidence.

Automated tests establish resistance to the specific
manipulations tested and do not constitute a comprehensive
security audit.

Experiments 005-007 have not yet been anchored on Parano1d.

## Next development milestones

- [x] Unified scientific evidence bundle verifier.
- [x] Standard and reconstruction verification.
- [x] Expanded 29-case adversarial testing suite.
- [ ] Experiment 008 using fresh calibration data.
- [ ] Broader cross-processor validation.
- [x] Reproducible automated scientific verifier tests.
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

---

## Phase 5 research update - 21 December 2026

### Expanded controlled quantum experiments

SmartSelect v0.3.0 extends calibration-aware physical
qubit selection to multiple randomly selected control
pairs, sampled without replacement.

The scientific verifier v0.3.0 independently recalculates
comparison statistics and verifies deterministic random
selection and circuit submission order.

| Experiment | Backend | Default | SmartSelect | Relative improvement |
|---|---|---:|---:|---:|
| 005 | IBM Fez | 1.766 | 1.936 | 9.63% |
| 006 | IBM Fez | 1.756 | 1.924 | 9.57% |
| 007 | IBM Kingston | 1.930 | 1.970 | 2.07% |
| 008 | IBM Kingston | 1.916 | 1.944 | 1.46% |
| 009 | IBM Kingston | 1.874 | 1.940 | 3.52% |

Cumulative controlled research:

- Five controlled experiments on two IBM quantum processors.
- 48 circuits and 48,000 genuine quantum measurements.
- SmartSelect achieved the highest observed witness score
  in all five experiments.
- Unweighted mean relative improvement over the recorded
  default configuration: approximately 5.25%.
- 64/64 scientific verifier test cases passed across
  versions, including overlapping test coverage.

### Experiment 008

- Backend: ibm_kingston
- Job ID: dckp4dhkg2os73emn4h0
- Default pair: [0, 1]
- SmartSelect pair: [88, 89]
- Random pair: [74, 75]
- Worst-ranked pair: [145, 146]
- Witness scores: default 1.916, best 1.944,
  random 1.920, worst -0.032.
- Eight circuits and 8,000 measurements.
- Evidence verification passed.

### Experiment 009

- Backend: ibm_kingston
- Job ID: dckphjss3rfc73bcl510
- Default pair: [0, 1]
- SmartSelect pair: [88, 89]
- Random pairs: [74, 75], [3, 16], [4, 5],
  [110, 111], [153, 154].
- Worst-ranked pair: [145, 146]
- Sixteen circuits and 16,000 measurements.
- Default witness score: 1.874.
- SmartSelect witness score: 1.940.
- Random witness scores: 1.860, 1.896, 1.920,
  1.902 and 1.906.
- Random mean: 1.8968.
- Random median: 1.902.
- Random sample standard deviation: approximately 0.02239.
- SmartSelect exceeded all five observed random scores.
- Relative improvement over random mean: approximately 2.28%.
- All evidence bundle verification checks passed.

### Current software and testing

- [SmartSelect v0.3.0](smartselect_v030.py)
- [Scientific Verifier v0.3.0](qnoid_science_verify_v030.py)
- [Reproducible testing documentation](tests/README.md)
- [v0.3.0 test report](tests/science_verify_test_report_v030.txt)

### Scientific limitations

The measured quantity is the two-basis witness
S = <XX> + <ZZ>, with ideal value 2 and separable
bound 1 under trusted local Pauli measurements.

Witness scores are not direct state fidelity measurements.
Reported relative improvements are descriptive comparisons
against the specific recorded default configuration.

Experiments were performed on two processors on one day.
Experiments 005 and 006 share calibration conditions,
as do Experiments 008 and 009. These are not five
independent calibration cycles.

Experiment 009 confidence intervals overlap between
SmartSelect and the default and random controls.
Direct confidence intervals for between-group differences
and broader comparative validation remain future work.

Cryptographic and scientific verification establishes
local evidence integrity and internal consistency.
It does not independently authenticate quantum hardware
provenance or establish universal scientific superiority.

Experiments 005-009 have not yet been anchored to
Parano1d. Unified blockchain evidence integration
is planned for Phase 6.

Phase 5 remains in progress.


## Phase 5 update: comparative statistical analysis

Development date: 22 December 2026 (UTC).

QNOID Statistical Analysis v0.1.0 provides a reproducible
comparative analysis of SmartSelect Experiments 005-009.

### Research scope

- Five controlled hardware experiments.
- IBM Quantum processors: ibm_fez and ibm_kingston.
- 48 circuits and 48,000 recorded quantum measurements.
- 24 independently recalculated group witness scores.
- 15 comparative statistical tests.
- Mean relative improvement over the tested default layout:
  5.25% (equally weighted across experiments).
- Selected pairs achieved higher observed witness scores
  than the default layout in all five experiments.

### Default-layout comparisons

| Experiment | Best minus default | 95% CI | Holm-adjusted p | Significant |
|---|---:|---:|---:|---|
| 005 | +0.170 | [0.1234, 0.2166] | 4.40752e-12 | Yes |
| 006 | +0.168 | [0.1197, 0.2163] | 3.7964e-11 | Yes |
| 007 | +0.040 | [0.0125, 0.0675] | 0.00880234 | Yes |
| 008 | +0.028 | [-0.0045, 0.0605] | 0.0913335 | No |
| 009 | +0.066 | [0.0287, 0.1033] | 0.00156045 | Yes |

Four of five default comparisons remain statistically
significant at alpha = 0.05 after Holm correction.
Experiment 008 is directionally positive but statistically
inconclusive under this analysis.

Three of ten exploratory random comparisons remain
significant after their separate Holm correction.

### Statistical methodology

The analysis uses two-sided approximate normal tests
for differences in witness scores, with sampling
variances calculated from binary measurement outcomes.

Holm corrections are applied separately to the five
default comparisons and ten exploratory random comparisons.

Reported comparative confidence intervals are unadjusted
95% normal intervals.

The analysis is retrospective and was not preregistered.

### Reproduce the analysis

From the repository root, using the configured Python
environment:

```powershell
.\.venv\Scripts\python.exe .\qnoid_statistics_v010.py
```

To generate a new structured report without overwriting
the preserved original:

```powershell
.\.venv\Scripts\python.exe .\qnoid_statistics_v010.py --output reproduced_statistics.json
```

### Statistical software and evidence

- [Statistical analysis software](qnoid_statistics_v010.py)
- [Original statistical prototype](qnoid_statistics_prototype.py)
- [Structured statistical report](qnoid_statistical_report_v010.json)
- [Report fingerprint](qnoid_statistical_report_v010.sha256)
- [Independent validation](tests/test_statistics_independent_v010.py)
- [Adversarial testing](tests/test_statistics_adversarial_v010.py)
- [Permanent test report](tests/statistics_test_report_v010.txt)

Independent validation reproduced 24 group calculations,
15 comparisons and 105 numerical comparison checks.

All 14 adversarial test cases passed, including rejection
of 13 manipulated reports. Both saved test programs
reproduced their results with 48 protected files unchanged.

### Interpretation and limitations

These findings support improved observed witness scores
for the selected pairs under the tested conditions.

They do not establish universal superiority, quantum
advantage, state fidelity, or independent IBM provenance.

The statistical analysis assumes independent measurements
and does not explicitly model hardware drift or
between-experiment dependence.

Experiments share calibration conditions in some cases.
The random-mean comparison is conditional on sampled
pairs and does not establish population-wide performance.

Separate Holm families do not provide a single correction
across all 15 comparisons.

Report completeness, duplicate comparison entries and
aggregate summary manipulation require further validation.

Phase 5 remains in progress. Expanded evidence anchoring
and the user-facing dashboard remain subsequent roadmap
phases. No additional IBM hardware runs were required
for this statistical development session.


## Consolidated statistical verification v0.2.0

Development checkpoint: 22 December 2026.

QNOID includes a consolidated, independently implemented statistical
verification tool for the historical dataset of Experiments 005-009.

The verifier checks report structure, exact experiment identities,
scientific metadata, trusted evidence fingerprints and numerical
consistency with the preserved measurement records.

### Recorded local validation

| Validation metric | Result |
|---|---:|
| Controlled experiments | 5 |
| Raw measurements | 48,000 |
| Experimental groups | 24 |
| Relative improvements | 5 |
| Statistical comparisons | 15 |
| Comparison numerical checks | 105 |
| Aggregate summary fields | 6 |
| Trusted experimental evidence files | 16 |
| Trusted software files | 2 |
| Integrated regression cases passed | 60/60 |
| Valid control cases accepted | 6/6 |
| Invalid cases correctly rejected | 54/54 |

The 60-case suite includes the original 40 integrated cases.
These are recorded local results, not independent third-party certification.

### Verification modes

Historical mode requires the exact pinned historical report fingerprint.

Candidate mode accepts equivalent report formatting and record ordering,
but independently checks the report against the same pinned evidence,
metadata requirements and numerical calculations.

From the repository root, using Python:

```bash
python qnoid_statistics_verify_v020.py --root . --report qnoid_statistical_report_v010.json --mode historical
```

```bash
python qnoid_statistics_verify_v020.py --root . --report qnoid_statistical_report_v010.json --mode candidate
```

Run the extended integrated regression suite:

```bash
python tests/test_statistics_integrated_extended_v020.py --root . --verifier-dir .
```

The consolidated verifier and integrated regression suite use Python's
standard library. No IBM credentials or new quantum hardware jobs are
required for these verification operations.

### Trust model and limitations

The verifier pins the trusted manifest fingerprint. The manifest pins
the experimental evidence and relevant historical software fingerprints.

The trust model requires an authentic verifier and a trusted reference
for its fingerprint. A locally stored fingerprint is not, by itself,
independent proof of authenticity.

The verification establishes consistency with preserved evidence.
It does not independently authenticate IBM hardware provenance,
prove scientific correctness beyond the implemented checks,
or establish exhaustive resistance to tampering.

The statistical analysis remains retrospective. Its assumptions and
limitations, including measurement independence, normal approximations,
hardware drift, repeated calibration conditions and multiple-comparison
families, remain applicable.

The v0.2.0 verifier is scoped to Experiments 005-009.
Future experiments require separately versioned verification support.

Cross-platform execution has not yet been demonstrated.

### Verification resources

- [Consolidated verifier](qnoid_statistics_verify_v020.py)
- [Trusted evidence manifest](qnoid_statistics_trusted_manifest_v010.json)
- [Extended regression suite](tests/test_statistics_integrated_extended_v020.py)
- [Release inventory](research/statistics_v020/statistics_release_inventory_v020.json)
- [Testing documentation](tests/README.md)

Historical development prototypes and recovered test sources are
preserved under `research/statistics_v020/`. These archival sources
are not all portable standalone programs.

This development occurred before the planned January 2027 hackathon
build period and must be disclosed in accordance with applicable rules.

Phase 5 remains in progress. The original eight-phase roadmap
is unchanged.


---

## Experiment 010 - Pre-specified fresh-calibration research

Completed on 22 December 2026 using IBM Quantum processor
`ibm_fez`, with SmartSelect v0.3.0.

This experiment extends the controlled research dataset
with materially different calibration conditions from
Experiments 005 and 006. The best-ranked physical pair
changed from [58, 71] to [142, 143].

The pre-execution protocol was preserved locally before
hardware submission. It specified the hypotheses,
statistical methodology and multiple-comparison correction.
This is local pre-specification, not independently
timestamped preregistration.

### Experimental configuration

- Hardware job: `dcldpe4s3rfc73bdje40`
- Seed: 5010
- Measurement bases: X and Z
- Groups: default, best, five random controls and worst
- Circuits: 16
- Shots per circuit: 1000
- Total measurements: 16000

### Observed witness scores

| Group | Physical pair | Witness score |
|---|---|---:|
| Default | [0, 1] | 1.832 |
| SmartSelect | [142, 143] | 1.948 |
| Random 01 | [9, 10] | 1.884 |
| Random 02 | [22, 23] | 1.942 |
| Random 03 | [25, 37] | 1.802 |
| Random 04 | [91, 92] | 1.862 |
| Random 05 | [112, 113] | 1.572 |
| Worst | [72, 73] | 0.900 |

The witness is S = <XX> + <ZZ>, with an ideal value of 2
and a separable-state bound of 1 under trusted local
Pauli measurements. It is not a direct fidelity measure.

### Pre-specified statistical comparisons

| Comparison | Absolute difference | Relative improvement | Holm-adjusted p |
|---|---:|---:|---:|
| Best versus default | 0.1160 | 6.33% | 1.804838e-08 |
| Best versus random mean | 0.1356 | 7.48% | 9.068365e-25 |

Both planned comparisons were directionally and
statistically supported at alpha = 0.05.

The unadjusted approximate 95% confidence intervals
for the absolute differences were:

- Best versus default: [0.075615, 0.156385]
- Best versus random mean: [0.109903, 0.161297]

SmartSelect exceeded all five sampled random controls
in observed score. Its advantage over the strongest
individual random control was only 0.006 and is
descriptive, not a demonstrated significant difference.

### Controlled research dataset update

Experiments 005-010 now comprise:

- Six controlled experiments.
- Two physical IBM Quantum processors.
- 64 circuits and 64000 locally verified measurements.
- Six observed improvements over default selection.
- Approximately 5.43% mean relative improvement over default,
  equally weighted across experiments.

The historical Experiments 005-009 statistical report
remains unchanged. Experiment 010 has its own separate
pre-specified statistical report and correction family.
No pooled significance claim is made across all six runs.

### Evidence and reproducibility

The experiment plan, hardware job record, raw measurement
results, pre-execution protocol, statistical report,
original analysis source and reproducibility test are
preserved with SHA-256 sidecars.

Scientific verifier v0.3.0 passed all bundle checks.
An alternative NumPy/SciPy implementation reproduced
the statistical calculations, including 16 numerical
cross-checks.

Isolated execution of the preserved analysis reproduced
the report byte-for-byte after normalizing its creation
timestamp.

See `tests/README.md` for reproduction instructions.

### Limitations and project status

The statistical tests assume independent sampling and
use approximate normal inference. Hardware drift and
systematic measurement errors are not explicitly modelled.
The random-mean comparison is conditional on the five
sampled physical pairs.

Local fingerprints and scientific consistency checks do
not independently authenticate IBM provenance. The
results do not establish universal SmartSelect superiority.

Experiment 010 is not yet anchored on Parano1d.
Unified blockchain evidence integration remains Phase 6.

This work was completed before the January 2027 hackathon
build period and is disclosed as pre-existing development.
The original eight-phase roadmap is unchanged.
Phase 5 remains in progress.


### Experiment 010: Protocol compliance verification

The preserved Experiment 010 protocol was checked against
the executed plan, embedded results plan, hardware job
record, raw measurements and statistical report.

All eight experimental groups matched the recorded
calibration preview, including their physical qubit pairs
and calibration ranking scores. All 16 circuits and
16,000 measurements satisfied the checked protocol
requirements.

Both planned statistical comparisons retained support
under the pre-specified Holm-adjusted decision rules.

The original compliance verification source is preserved
in `tests/test_experiment_010_protocol_compliance_original.py`
with its SHA-256 sidecar.

The preserved standalone test executed successfully.
A separate output-validation wrapper initially rejected
a legitimate repeated summary marker. Its validation
scope was corrected to the final summary section without
changing the original scientific test or experimental
evidence. All 12 expected summary markers subsequently
passed, and all 143 protected local files remained
unchanged during the corrected execution.

These checks establish local protocol consistency and
computational repeatability. They do not independently
authenticate IBM provenance, protocol creation time,
complete processor calibration stability or the absence
of undisclosed hardware jobs.

Experiment 010 blockchain anchoring remains pending
under the original unified blockchain integration roadmap.


## Experiment 011 - Fresh-calibration Kingston research

Experiment 011 extends the controlled two-qubit SmartSelect
research programme to a changed calibration on IBM Kingston.

- Experiment: 011
- Backend: ibm_kingston
- IBM job ID: dclegr1kg2os73ennv1g
- Random seed: 5011
- Measurement circuits: 16
- Shots per circuit: 1000
- Total measurements: 16000
- Random control pairs: 5

The locally recorded pre-execution protocol specified two
statistical comparisons before hardware execution.

### Observed witness scores

| Selection group | Witness score |
| --- | ---: |
| Default | 1.924 |
| SmartSelect best | 1.958 |
| Random 01 | 0.088 |
| Random 02 | 1.908 |
| Random 03 | 1.156 |
| Random 04 | 1.848 |
| Random 05 | 1.862 |
| Worst | 0.100 |

The random-control mean was 1.3724 and the median was 1.848.
All five random controls were retained.

### Pre-specified statistical results

| Comparison | Absolute difference | Relative improvement | Holm-adjusted p |
| --- | ---: | ---: | ---: |
| Best versus default | 0.0340 | 1.7672% | 0.0257221 |
| Best versus random mean | 0.5856 | 42.6698% | 3.4985e-305 |

Both planned comparisons met the pre-specified directional
and statistical decision rules.

The unadjusted 95% confidence intervals were approximately
[0.004122, 0.063878] and [0.554878, 0.616322], respectively.

The large improvement against the random mean is conditional
on the five sampled pairs and is strongly influenced by poorly
performing random controls. The descriptive improvement over
the random median was 0.110 witness units.

The witness score is not quantum state fidelity.
The statistical model assumes independent sampling and does
not fully account for hardware drift or systematic dependence.

### Verification and reproducibility

All 16000 raw measurements, eight group scores and sixteen
numerical statistical cross-checks were verified.

The original statistical analysis and protocol compliance
source files were preserved with SHA-256 fingerprints.

The standalone protocol compliance test passed with zero
source adaptations and all sixteen expected summary markers.
All 157 protected project files remained unchanged.

Statistical reproduction uses the same hardware observations;
it is not independent hardware replication.

Local fingerprints and timestamps establish local consistency,
not independently authenticated IBM provenance or preregistration.

### Controlled research programme status

Experiments 005 through 011 now comprise seven controlled
experiments, eighty circuits and 80000 measurements across
IBM Fez and IBM Kingston.

SmartSelect produced a higher observed witness score than
default selection in all seven experiments. Six comparisons
were statistically supported under their respective analyses.

These results are not a pooled significance test and do not
establish universal superiority across quantum hardware.

The historical statistical report remains unchanged.
Experiment 011 blockchain anchoring remains pending Phase 6.

The original eight-phase roadmap remains unchanged.
This research was conducted before the hackathon build period.


## Experiment 011 - Historical reproducibility closeout

The original Experiment 011 reproducibility test has been
preserved at:

`tests/test_experiment_011_reproducibility_original.py`

Its SHA-256 fingerprint is:

`4f1ab664e5f2eacf10c7ec0b09d24f99db2215eb0065c01ad92c4aaa3618e7cc`

A subsequent isolated historical execution reproduced all
16,000 recorded measurements, eight group scores, sixteen
numerical cross-checks and both pre-specified statistical
decisions.

All sixteen non-timestamp statistical report fields matched
exactly. After normalising the report creation timestamp,
the reproduced report matched the original byte-for-byte.

The original report SHA-256 remains:

`8c8da0beeac3ee38e3ac27b33c1174c9b4ab907bdeb515c9a6563eeeb78fa2e4`

This demonstrates computational reproducibility from preserved
evidence, not a new hardware replication, independent
third-party validation or authenticated quantum provenance.

The historical execution required an isolated reconstruction
of the earlier repository and an in-memory working-directory
adaptation. The preserved source and original evidence
were not modified.

---

## SmartSelect v0.4.0 - Pre-Experiment 012 Checkpoint

**Status:** Offline implementation and regression validation completed.
Live hardware validation remains pending.

SmartSelect v0.4.0 extends the earlier two-qubit Bell-state research
programme into controlled three-qubit GHZ-state experiments.

### Experiment 012 design

| Parameter | Planned configuration |
|---|---|
| Quantum processor | IBM Fez |
| Quantum state | Three-qubit GHZ |
| Comparison groups | 9 |
| Measurement settings | ZZZ, XXX, XYY, YXY, YYX |
| Circuits | 45 |
| Shots per circuit | 1,000 |
| Total planned measurements | 45,000 |
| Selection seed | 5012 |
| Submission seed | 15012 |
| Transpiler seed | 7 |

The comparison groups comprise calibration-selected best and worst
chains, default and native transpiler controls, and five seeded
random controls. Named group overlaps are retained and disclosed.

The scientific analysis uses a GHZ fidelity estimator with
Clopper-Pearson confidence intervals and Bonferroni adjustment
across the 45 measurement settings.

The selection score is a calibration-based heuristic, not a
guarantee of superior hardware performance.

### Evidence integrity and execution safeguards

The implementation preserves exact compiled QPY circuit artifacts,
semantic circuit fingerprints, calibration snapshots, submission
ordering, software fingerprints and independently retained trust
references.

The operational pathway separates preview, explicit submission
and existing-job recovery. Preview does not submit a quantum job.

Session evidence and submission intent are persisted before
submission. Returned job identifiers and recovered results are
bound to the preceding evidence chain.

Uncertain submissions are not automatically retried.
Existing execution records are protected against overwrite.

### Offline validation

- 42 Python source files and 42 SHA-256 sidecars verified.
- Seven consolidated regression suites completed successfully.
- Integrated scientific pathway tested with 45,000 artificial
  measurements using actual Qiskit measurement containers.
- Nine independently specified synthetic fidelity expectations
  reproduced successfully.
- All 45 compiled circuit artifacts restored and verified.
- Submission and recovery controller safeguards tested using
  artificial service and job fixtures.
- No real IBM quantum hardware jobs submitted during these tests.

### Operational entry point

The operational entry point is `smartselect_v040_cli.py`.

Earlier controller modules are retained as historical development
stages. The CLI uses the final session-bound submission and
recovery controllers.

The validated environment uses:

- Qiskit 2.6.3
- Qiskit IBM Runtime 0.53.0
- NumPy 2.5.5
- SciPy 1.18.1

### Research limitations

Offline validation establishes behaviour under the tested
conditions. It does not establish real quantum hardware
performance, authenticated hardware provenance or universal
software correctness.

Result association depends on the provider returning circuit
results in submission order.

The calibration freshness safeguard concerns retrieval timing
and snapshot consistency; it does not guarantee that the
underlying physical calibration is recent.

Some historical regression scripts retain local environment
and archived-source dependencies. Portability improvements
are planned separately.

Blockchain anchoring can demonstrate evidence integrity and
timestamped commitment. It cannot independently establish
scientific correctness or authenticate the origin of measurements.

Experiment 012 has not yet been executed on real quantum hardware.

### SmartSelect v0.4.0 SDK compatibility correction

On 24 December 2026, the initial Experiment 012 hardware
submission attempt stopped during IBM Executor Sampler
construction because the installed runtime expected a
different SamplerOptions class.

The session-record module now imports SamplerOptions from
qiskit_ibm_runtime.options_models.sampler.

The scientific configuration, experiment dimensions and
measurement methodology remain unchanged.

Post-correction validation completed:

- Operational software inventory: 84/84 verified.
- Python source compilation: 42/42 passed.
- Installed package versions: 4/4 matched.
- Actual Executor Sampler constructor: passed offline.
- Consolidated regression suites: 7/7 passed.
- Regression rejection tests: 185/185 passed.
- Isolated historical reconstruction: 317/317 verified.
- Original preview evidence: 51/51 preserved.

These checks establish offline software behaviour and
evidence integrity within the tested scope. They do not
establish successful live quantum execution.

Experiment 012 remains pending a fresh calibration preview
and renewed explicit hardware authorization.


## Experiment 012 - Three-qubit GHZ hardware research

Completed on 24 December 2026 using IBM Fez and
SmartSelect v0.4.0.

This section supersedes the earlier pending-execution
checkpoint statements retained above.

### Experimental configuration

- Physical quantum processor: IBM Fez.
- Target state: positive three-qubit GHZ state.
- Nine experimental groups.
- Five measurement settings per group.
- Measurement settings: ZZZ, XXX, XYY, YXY and YYX.
- 1,000 measurements per circuit.
- 45 circuits and 45,000 total measurements.
- Five random-layout control groups.

### Observed GHZ fidelities

| Group | Fidelity |
| --- | ---: |
| SmartSelect best | 95.425% |
| Default | 89.750% |
| Native | 94.125% |
| Random 01 | 92.675% |
| Random 02 | 90.425% |
| Random 03 | 78.075% |
| Random 04 | 91.675% |
| Random 05 | 89.625% |
| Random mean | 88.495% |
| Worst | 17.375% |

The calibration-selected best group achieved the highest
observed fidelity among the nine experimental groups.

Its estimated fidelity advantages were:

- Default: 5.675 percentage points.
- Native: 1.300 percentage points.
- Random mean: 6.930 percentage points.
- Worst: 78.050 percentage points.

### Statistical interpretation

The analysis used exact Clopper-Pearson binomial intervals
with Bonferroni adjustment across 45 measurement settings.

The simultaneous confidence construction targets at least
95% family-wise coverage under the stated sampling model.

| Comparison | Difference | Simultaneous interval |
| --- | ---: | ---: |
| Best versus default | 5.675 pp | -1.095 to 12.348 pp |
| Best versus native | 1.300 pp | -4.553 to 7.129 pp |
| Best versus random mean | 6.930 pp | 0.049 to 13.695 pp |
| Best versus worst | 78.050 pp | 67.022 to 87.885 pp |

The intervals exclude zero for the random-mean and worst
comparisons, but not for the default and native comparisons.

The random-mean comparison only narrowly excludes zero.

Eight of the nine groups satisfied the adopted GHZ fidelity
entanglement criterion using their conservative lower bounds.

These findings concern this particular hardware experiment.
They do not establish universal SmartSelect superiority,
independent hardware replication or a general quantum
computational advantage.

### Evidence and reproducibility

The original experiment contains 55 preserved evidence files,
including 45 compiled QPY circuit artifacts and ten JSON
records.

Independent local verification reconstructed all 45,000 raw
measurements, measurement success counts, group fidelities,
variance estimates, confidence intervals and comparison
decisions.

The original operational software inventory of 84 files
remains unchanged following hardware execution.

Original results SHA-256:

`9ec52158e9556248a0cef91a0c32646a311d6bc7fe27049a7b7d3980e8f0a51f`

The evidence fingerprint authenticates the retained local
artifact against the trusted reference. It does not
independently authenticate IBM as the measurement origin.

### Engineering and reproducibility improvements

Following Experiment 012, ten engineering amendment
milestones were addressed through an additive programme.

Five supporting modules and eight regression modules were
introduced, with thirteen corresponding SHA-256 sidecars.

The resulting 26 files passed isolated staging validation,
controlled promotion and post-promotion regression.

Improvements include:

- Portable project path resolution.
- Authenticated historical archive handling.
- Restricted offline historical execution.
- Actual installed IBM SDK compatibility regression.
- Empty-token rejection regression.
- Zero-count measurement compatibility.
- Historical group-label compatibility.
- Transitive fingerprint dependency analysis.

All eight amendment regression processes completed
successfully in staging and following local promotion.

One Windows symbolic-link test was skipped because the
required privileges were unavailable. Separate Windows
junction validation passed.

### Current limitations and status

The historical scientific launcher currently supports
the preserved GHZ methodology replay only.

Some regression modules require separately retained,
authenticated historical fixtures.

Python audit-hook restrictions are not an operating-system
security sandbox.

The fingerprint dependency mechanism reports potential
downstream impacts; it does not automatically rewrite
fingerprints.

Experiment 012 hardware execution and local scientific
verification are complete. Blockchain anchoring,
publication review and GitHub synchronisation remain
outstanding at this checkpoint.

The existing Phase 5 research roadmap remains unchanged.


<!-- QNOID_DECEMBER_2026_RESEARCH_UPDATE_V100 -->

## Research progress - 25 December 2026

QNOID is developing calibration-aware quantum computing
research and tamper-evident scientific evidence verification
for integration with the Parano1d blockchain.

### SmartSelect v0.4.0 replication programme

Three of five planned IBM Fez experiments have been completed,
scientifically checked and preserved.

- Completed measurements: 135,000 of 225,000.
- Completed circuits: 135 of 225.
- Completed hardware runs: 3 of 5.
- Measurements per run: 45,000.
- Experimental groups per run: 9.
- Measurement settings per group: 5.
- Shots per circuit: 1,000.

The following figures are GHZ fidelity estimates:

| Run | SmartSelect | Default | Native Qiskit | Random mean | Worst |
| --- | ---: | ---: | ---: | ---: | ---: |
| 012 | 95.425% | 89.750% | 94.125% | 88.495% | 17.375% |
| 012-R1 | 94.100% | 89.150% | 94.350% | 92.770% | 18.625% |
| 012-R2 | 95.025% | 89.650% | 94.275% | 87.560% | 19.175% |
| Mean | 94.850% | 89.517% | 94.250% | 89.608% | 18.392% |


SmartSelect exceeded the default selection point estimate
in all three completed runs, with a mean paired advantage
of 5.333 percentage points.

The mean paired advantage over native Qiskit selection
was 0.600 percentage points.

Statistically established superiority over default or native
Qiskit selection has not yet been demonstrated.

The completed runs are not independent evidence of
performance across different quantum processors.

### Research extensions

The Native Selection Audit examines selected Qiskit
layout-selection mechanisms and historical calibration
relationships.

The Extended Calibration Collector v0.1.0 captures and
compares additional calibration information relevant to
future circuit-specific selection research.

ECC is currently a research software snapshot rather than
a validated portable standalone release.

The five-run statistical protocol is partially prospective:
it was committed after the original experiment and R1,
before R2, R3 and R4.

The SmartSelect v0.4.0 algorithm and committed statistical
protocol remain unchanged.

### Research evidence

See the proposed versioned research update:

[December 2026 research snapshot](research/december_2026_update_v100/README.md)

Research snapshot manifest SHA-256:

`f26d6cb5720837bd505dc69353782b10d76117e01e917c7896454d974495501d`

The R2 assessment derivative excludes its private job
identifier while preserving the remaining scientific fields.

Private hardware archives and historical command archives
are excluded from this repository update.

SHA-256 commitments support evidence integrity. They do
not independently prove hardware origin, scientific
correctness or the time of evidence creation.

### Next research milestones

- Complete experiments 012-R3 and 012-R4.
- Perform the committed five-run statistical analysis.
- Consolidate and verify the scientific evidence.
- Continue QuantumShield development.
- Continue planned Parano1d evidence integration.

The original eight-phase development roadmap remains
in place.

## QuantumShield order-11 integration checkpoint

Research update: 26 December 2026.

SmartSelect and QuantumShield integration work has progressed
through QS-SCO-076.

The order-11 research log records oracle verification,
circuit equivalence and live IBM calibration-aware optimisation.

See [QuantumShield Order-11 Development Log](research/quantumshield/ORDER11_DEVELOPMENT_LOG.md).

The public-key-only ECDLP recovery experiment and classical
performance comparison remain outstanding.

No claim of practical blockchain key recovery is made.

## QNOID Universal Evidence Verification - 27 December 2026

The QNOID dashboard now provides a prepared universal evidence
verification interface for three complete research packages,
covering 71 archive members and 53 original NFT-committed files.

The approved dashboard design includes a Software Library,
publication counts, research methodology classifications,
copyable fingerprints and a single-action public verifier.

The public outcome is VERIFIED or NOT VERIFIED. Verified downloads
are offered only when every required evidence check passes.

See [Universal Evidence Verification](docs/UNIVERSAL_EVIDENCE_VERIFICATION.md)
for usage, research coverage, architecture, trust limitations and
the approved presentation standard.

The standalone downloadable verifier remains the next development
milestone. Hosted acceptance is recorded separately.
