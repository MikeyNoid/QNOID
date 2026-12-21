# QNOID Scientific Verifier Tests

This directory contains automated regression tests, test execution reports and SHA-256 fingerprints for the QNOID Scientific Evidence Verifier.

The initial test suite covers 16 scenarios, including valid experimental evidence, cryptographic integrity, scientific calculation consistency and tampering detection.

All 16 tests passed across three consecutive runs.

## Running the tests

From the QNOID repository root:

```powershell
.\.venv\Scripts\python.exe .\tests\test_science_verify.py
```

These tests validate local evidence integrity and calculation consistency. They do not establish independent quantum provenance or comprehensive security.
