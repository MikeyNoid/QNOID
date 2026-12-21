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

