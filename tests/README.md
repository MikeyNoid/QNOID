# QNOID Scientific Verifier Tests

This directory contains automated regression tests,
adversarial tests, execution reports and SHA-256
fingerprints for the QNOID Scientific Verifier.

## Test suite history

| Verifier version | Test cases | Successful runs | Result |
|---|---:|---:|---|
| v0.1.0 | 16 | 3 | PASS |
| v0.2.2 | 29 | 2 | PASS |

Across both versions, 45 test cases have passed,
with some overlapping coverage.

## Scientific Verifier v0.2.2

The expanded suite verifies complete experimental
evidence bundles in standard and reconstruction modes.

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

The suite includes three genuine evidence bundles
and 26 deliberately invalid evidence scenarios.

Selected tampering tests regenerate SHA-256 fingerprints
to exercise deeper internal consistency checks.

All manipulated evidence is generated in temporary
directories. The suite checks that original evidence
files and the verifier remain unchanged.

## Requirements

- Python with SciPy installed.
- Complete QNOID experimental evidence files.
- Corresponding SHA-256 fingerprints.

The recorded v0.2.2 tests used Python 3.14.11.

No IBM API key, quantum hardware execution, wallet
credentials or blockchain connection is required.

## Running the tests

From the QNOID repository root, using the configured
Python virtual environment:

### Original baseline suite

```powershell
.\.venv\Scripts\python.exe .\tests\test_science_verify.py
```

### Expanded evidence bundle suite

```powershell
.\.venv\Scripts\python.exe .\tests\test_science_verify_v022.py
```

A successful expanded test execution should report:

- Ran 29 tests.
- OK.
- Original evidence and verifier preserved: PASS.
- Process exit code 0.

## Recorded v0.2.2 execution results

Date: 21 December 2026.

| Execution | Tests passed | Duration |
|---|---:|---:|
| First | 29/29 | 72.756 seconds |
| Second | 29/29 | 72.776 seconds |

Both executions preserved the original evidence
and verifier.

The second execution was captured in the test report
and returned exit code 0.

## Testing resources

- [Original test suite](test_science_verify.py)
- [Original clean report](science_verify_test_report_clean_v010.txt)
- [Expanded test suite](test_science_verify_v022.py)
- [Expanded test suite fingerprint](test_science_verify_v022.sha256)
- [Expanded test report](science_verify_test_report_v022.txt)
- [Expanded report fingerprint](science_verify_test_report_v022.sha256)
- [Unified Scientific Verifier](../qnoid_science_verify_v022.py)

## Verification limitations

These tests validate local evidence integrity,
internal consistency and resistance to the specific
manipulations tested.

They do not establish independently authenticated
quantum provenance, full circuit equivalence,
independent default transpilation or resistance
to all internally consistent fabricated evidence.

The testing suites do not constitute a comprehensive
security audit.

---

## Scientific Verifier v0.3.0

### Reproducible integration and adversarial testing

Files:

- [Synthetic integration script](test_synthetic_integration_v030.py)
- [Adversarial test script](test_adversarial_v030.py)
- [Execution report](science_verify_test_report_v030.txt)

Each file has an accompanying SHA-256 fingerprint.

From the project root, run:

```powershell
.\.venv\Scripts\python.exe .\tests\test_synthetic_integration_v030.py
```

The script prints a SYNTHETIC FOLDER path.
Pass that exact path to the adversarial script:

```powershell
.\.venv\Scripts\python.exe .\tests\test_adversarial_v030.py "SYNTHETIC_FOLDER_PATH"
```

Replace SYNTHETIC_FOLDER_PATH with the actual path
printed by the first script.

The integration script uses recorded Experiment 008
calibration information as a fixture and generates
explicitly labelled artificial measurement data.

No IBM hardware execution or API credentials are required.

### Recorded results

- Synthetic integration: PASS.
- Synthetic measurements verified: 16,000.
- Group selection replay: 8/8.
- Submission order replay: PASS.
- Random comparison statistics: 11/11.
- Adversarial test cases: 19/19.
- Protected files unchanged: 10/10.
- Overall reproducibility: PASS.

Cumulative scientific verifier testing:

| Version | Test cases passed |
|---|---:|
| v0.1.0 | 16/16 |
| v0.2.2 | 29/29 |
| v0.3.0 | 19/19 |
| Total | 64/64 |

These totals include overlapping test coverage.
They do not represent 64 distinct attack techniques.

SmartSelect producer self-tests are counted separately.

Testing demonstrates detection of the specific
manipulations exercised, not comprehensive security
assurance or independent quantum provenance.


## Statistical validation v0.1.0

Added 22 December 2026.

### Independent numerical validation

- [Test source](test_statistics_independent_v010.py)
- [Source fingerprint](test_statistics_independent_v010.sha256)

This fixed regression test independently reconstructs
group statistics from recorded measurement bitstrings.

Verified:

- 16 experimental evidence fingerprints.
- Statistical software and scientific verifier fingerprints.
- 24 group calculations.
- 15 statistical comparisons.
- 105 numerical comparison checks.
- Both Holm correction families.

### Adversarial statistical testing

- [Test source](test_statistics_adversarial_v010.py)
- [Source fingerprint](test_statistics_adversarial_v010.sha256)

All 14 cases passed:

1. Valid control.
2. Report fingerprint tampering.
3. Incorrect witness score.
4. Incorrect sampling variance.
5. Incorrect difference.
6. Incorrect standard error.
7. Incorrect z-statistic.
8. Incorrect p-value.
9. Incorrect lower confidence bound.
10. Incorrect upper confidence bound.
11. Incorrect Holm correction.
12. Incorrect random mean comparison.
13. Incorrect evidence fingerprint.
14. Incorrect software fingerprint.

The tests use temporary copies and, where appropriate,
update the expected report fingerprint to exercise
deeper mathematical validation.

### Reproduce both tests

Run from the repository root:

```powershell
.\.venv\Scripts\python.exe .\tests\test_statistics_independent_v010.py
.\.venv\Scripts\python.exe .\tests\test_statistics_adversarial_v010.py
```

### Preserved results

- [Permanent testing report](statistics_test_report_v010.txt)
- [Report fingerprint](statistics_test_report_v010.sha256)

Both saved programs passed on repeat execution.
All 48 protected files remained unchanged.

Cumulative scientific verifier and statistical adversarial
test cases passed: 78/78 across software versions.

This count includes overlapping cases and excludes
producer self-tests and individual numerical checks.

### Testing limitations

The independent validator is a fixed regression test
for the preserved statistical report, not a general-purpose
statistical report validator.

The adversarial suite is not exhaustive. Report completeness,
duplicate comparison entries and aggregate summary
manipulation require additional validation.

These tests do not establish statistical assumptions,
independent IBM provenance or comprehensive security.


## Integrated statistical verification regression v0.2.0

The consolidated statistical verifier is supported by two preserved
portable regression suites:

| Suite | Recorded local result |
|---|---:|
| `test_statistics_integrated_v020.py` | 40/40 |
| `test_statistics_integrated_extended_v020.py` | 60/60 |

The extended suite includes the original 40 cases.
These results must not be added together as 100 distinct cases.

### Reproduction

Run from the repository root:

```bash
python tests/test_statistics_integrated_v020.py --root . --verifier-dir .
```

```bash
python tests/test_statistics_integrated_extended_v020.py --root . --verifier-dir .
```

For Windows PowerShell with the project's existing virtual environment:

```powershell
.\.venv\Scripts\python.exe .\tests\test_statistics_integrated_extended_v020.py --root . --verifier-dir .
```

The integrated suites require the preserved historical report,
trusted manifest, consolidated verifier and 18 trusted input files.

They do not require the original downloaded GitHub ZIP archive,
PowerShell command history, IBM credentials or quantum hardware access.

### Coverage

The extended suite covers:

- Genuine historical and candidate reports.
- Equivalent candidate formatting and record reordering.
- Missing, duplicate and unexpected report identities.
- Invalid numerical types and ranges.
- Altered witness scores, variances and relative improvements.
- Altered statistical comparisons and Holm corrections.
- Altered aggregate summaries and scientific metadata.
- Duplicate JSON keys, malformed JSON and non-finite numbers.
- Missing or altered trusted evidence and software.
- Coordinated evidence, report and manifest tampering.
- Invalid command-line verification modes.

The recorded extended result was 60/60: six valid controls accepted
and 54 invalid cases correctly rejected.

Expected verifier exit codes are 0 for successful verification,
1 for verification failure and 2 for invalid command-line arguments.

The suites use temporary copies for evidence tampering tests.
Recorded executions confirmed that trusted original inputs and
protected verification files remained unchanged.

### Historical development sources

Original recovered tests, prototypes and intermediate components
are preserved under `research/statistics_v020/`.

Some archived sources depend on their original development environment.
They are retained for traceability rather than advertised as portable
standalone regression programs.

### Limitations

Passing these tests demonstrates the expected behaviour for the
specified cases, not exhaustive security assurance.

The tests do not independently authenticate IBM provenance.
Cross-platform execution has not yet been demonstrated.
The verifier remains scoped to Experiments 005-009.


---

## Experiment 010 - Statistical reproducibility

Added 22 December 2026.

### Scientific verification

From the QNOID repository root on the tested Windows
environment, run:

```powershell
.\.venv\Scripts\python.exe .\qnoid_science_verify_v030.py --plan ".\experiment_010_plan_20261222T202525502247Z.json" --job ".\experiment_010_job_20261222T202525502247Z.json" --results ".\experiment_010_results_20261222T202525502247Z.json"
```

Expected result: all evidence bundle checks passed,
16000 measurements verified, exit code 0.

### Preserved statistical analysis

`experiment_010_statistical_analysis_original.py`

This is the original report-producing source recovered
from PowerShell history. It uses exclusive file creation
and must not be run directly against an existing report.

### Preserved reproducibility test

`tests/test_experiment_010_reproducibility_original.py`

Run from the original repository location:

```powershell
Set-Location "$HOME\QNOID"
.\.venv\Scripts\python.exe .\tests\test_experiment_010_reproducibility_original.py
```

The test retains its original working-directory guard
and expects the pinned input files in the repository root.

The tested environment uses NumPy 2.5.5 and SciPy 1.18.1.
Exact numerical reproduction in other environments has
not yet been established.

The test copies seven fingerprinted inputs into a
temporary directory and adapts only the report producer's
working-directory safeguard in the temporary source.

It checks that all four original analysis functions
remain unchanged, executes the analysis in isolation,
and compares the reproduced report with the original.

Expected checks:

- Eleven trusted input fingerprints.
- 16000 measurements reproduced.
- Two statistical comparisons reproduced.
- All non-timestamp report fields matched.
- Timestamp-normalized byte reproduction.
- Eleven original protected files unchanged.
- Temporary directory removed.
- Exit code 0.

Expected normalized report SHA-256:

`ae7f03c605d30eb5774f5c5e71792c2bc7f4a902522685ce00e416f8783bc831`

The original reproducibility test passed as an inline
PowerShell/Python execution before its source was
recovered and preserved. The recovered standalone
file was syntax-checked and fingerprinted.

This is computational reproduction of the same
experimental dataset, not independent hardware
replication or independent provenance verification.

The test requires no IBM credentials, hardware jobs
or Parano1d transactions.

The existing historical Experiments 005-009 statistical
verification suite remains unchanged.


### Experiment 010 original protocol compliance test

Preserved source:

`tests/test_experiment_010_protocol_compliance_original.py`

SHA-256:

8f4186284299508b32b2462f58e62e1918419192e4d05aea53fe15e341f44aae

Run from the original QNOID repository root using
the existing Python virtual environment:

```powershell
.\.venv\Scripts\python.exe -B .\tests\test_experiment_010_protocol_compliance_original.py
```

The test checks pinned evidence fingerprints,
experimental parameters, calibration preview group
consistency, circuit coverage, raw measurements,
statistical methodology, recorded chronology and
protected input integrity.

Validated standalone results:

- Protected inputs: 8/8.
- Calibration groups: 8/8.
- Circuits: 16/16.
- Measurements: 16,000/16,000.
- Planned statistical comparisons: 2/2.
- Standalone exit code: 0.

An initial outer wrapper marker-validation error was
corrected without modifying this original test.
The corrected wrapper verified all 12 expected final
summary markers and all 143 protected repository files.

This original test is machine-specific and requires
the preserved Experiment 010 evidence and software.
Cross-platform portability has not been established.

No IBM hardware submission is required.


## Experiment 011 - Preserved protocol compliance test

Original test source:

`tests/test_experiment_011_protocol_compliance_original.py`

Original SHA-256 sidecar:

`tests/test_experiment_011_protocol_compliance_original.sha256`

Run from the QNOID repository root using the existing
Windows virtual environment:

```powershell
.\.venv\Scripts\python.exe -B .\tests\test_experiment_011_protocol_compliance_original.py
```

The original test was preserved from PowerShell history
entry 311 with LF line endings and no source logic changes.

Source SHA-256:

ce7f1dae7d4070da24173f8ed3299bf6321df58e2bab94526252d76d66081db3

### Standalone validation results

| Check | Result |
| --- | --- |
| Trusted input fingerprints | 10/10 |
| Calibration preview groups | 8/8 |
| Historical calibration changes | 3/3 |
| Submission order | 16/16 |
| Physical layouts | 16/16 |
| Raw measurements | 16000 |
| Random controls retained | 5/5 |
| Planned statistical comparisons | 2/2 |
| Statistical decision rules | 2/2 |
| Protocol limitations | 11/11 |
| Execution policies | 9/9 |
| Local chronology | PASS |
| Source adaptations | 0 |
| Standalone Python exit code | 0 |

The external Step 142E.4 wrapper additionally verified all
157 protected project files before and after execution,
seven sidecars and sixteen exact final-summary markers.

The original source remained unchanged and no additional
hardware jobs were submitted.

The test checks local protocol compliance and evidence
consistency. It does not authenticate IBM provenance or
independently prove preregistration.

The original statistical analysis source is separately
preserved in `experiment_011_statistical_analysis_original.py`
with its adjacent SHA-256 sidecar.

Its statistical reproduction uses the existing measurements
rather than submitting a new quantum hardware experiment.


## Experiment 011 - Historical reproducibility closeout

Preserved test:

`test_experiment_011_reproducibility_original.py`

Fingerprint sidecar:

`test_experiment_011_reproducibility_original.sha256`

Original source SHA-256:

`4f1ab664e5f2eacf10c7ec0b09d24f99db2215eb0065c01ad92c4aaa3618e7cc`

The preserved test is historical and must not be assumed
to run directly against a later repository revision.

The successful Step 142E.6C.2 execution reconstructed
155 historical files from trusted archives 18 and 19.
Only the outer working-directory safeguard was adapted
in memory. The nested statistical analysis retained its
original isolation procedure.

The test reproduced all sixteen circuits, 16,000 recorded
measurements, eight group scores, sixteen numerical
cross-checks and both statistical decisions.

All sixteen non-timestamp report fields matched exactly.
The timestamp-normalised report matched the original
bytes and SHA-256 fingerprint.

All 159 live protected files remained unchanged.
Both trusted archives remained unchanged.
Temporary directories were removed and both execution
exit codes were zero.

This test verifies computational reproducibility under
the preserved analysis methodology and software versions.
It does not establish independent quantum hardware
replication or scientific validity beyond its stated scope.


## Experiment 012 - Engineering amendment regression

On 24 December 2026, eight additional regression modules
were validated in isolated staging and following controlled
promotion into the live QNOID project.

### Recorded post-promotion results

| Regression module | Recorded result |
| --- | --- |
| test_qnoid_paths.py | 10 passed, 1 skipped |
| test_qnoid_historical_runner.py | 9/9 passed |
| test_qnoid_execution_guard.py | 43/43 passed |
| test_qnoid_historical_launcher.py | 35/35 passed |
| test_qnoid_ibm_sdk.py | 38/38 passed |
| test_qnoid_empty_token.py | 5/5 passed |
| test_qnoid_measurement_compatibility.py | PASS |
| test_qnoid_fingerprint_dependencies.py | 22/22 passed |

The measurement compatibility regression replayed all
45,000 original measurements and all 45 submission
group mappings.

It explicitly covered the legitimate zero-count outcome
found in Experiment 012, omitted zero outcomes and fully
normalized measurement counts.

The historical launcher reproduced the preserved GHZ
methodology validation, including nine reference states
and twenty random-state cross-checks.

### Execution requirements

The regression modules have different execution interfaces.
They must not be assumed to support a single unrestricted
test-discovery command.

The validated execution used separate Python processes,
with isolated interpreter mode, disabled bytecode writes
and UTF-8 mode.

Historical and measurement regressions may require
authenticated external archives, manifests and preserved
experiment artifacts.

The validated environment used Qiskit 2.6.3, Qiskit IBM
Runtime 0.53.0, NumPy 2.5.5 and SciPy 1.18.1.

### Regression safeguards and limitations

The actual installed IBM SDK constructor was exercised
offline. Empty-token regression confirmed rejection before
service construction.

Expected local initialization probes were classified
separately from deliberate guard rejection tests.

Python audit-hook restrictions are not an operating-system
security sandbox.

The historical launcher currently supports the preserved
GHZ methodology test only.

The fingerprint dependency mechanism is read-only and
reports potential transitive impacts. It does not
automatically modify fingerprints.

One symbolic-link test was skipped due to Windows
privilege restrictions. Separate junction validation
completed successfully.

### Protected inventory

At the post-promotion checkpoint:

- Original live files: 377/377 verified.
- Promoted amendment files: 26/26 verified.
- Combined authenticated live inventory: 403/403 verified.
- Complete staged inventory: 403/403 verified.
- Historical profile files: 302/302 verified.
- Historical archives: 3/3 verified.
- Experiment 012 preservation archive: matched.
- Promotion receipt: matched.

These results establish the recorded local regression
behaviour within the tested scope. They do not establish
universal correctness or independent hardware provenance.
