# QNOID Unified Scientific Evidence v0.2.0

## Release candidate

QNOID combines quantum computing research with
tamper-evident blockchain evidence preservation.

This package contains two separate SmartSelect
three-qubit GHZ hardware experiments conducted
using IBM Quantum backend ibm_fez.

- Experiment 012: 45,000 measurements.
- Experiment 012-R1: 45,000 measurements.
- Combined measurements: 90,000.
- Combined circuits: 90.
- Unified public verifier: v0.2.0.
- Recorded regression tests: 40/40 passed.

## Scientific findings

| Metric | Original | Replication |
|---|---:|---:|
| SmartSelect fidelity | 95.425% | 94.100% |
| Default fidelity | 89.750% | 89.150% |
| Native fidelity | 94.125% | 94.350% |
| Random mean fidelity | 88.495% | 92.770% |
| Worst fidelity | 17.375% | 18.625% |
| Positive comparison intervals | 2/4 | 1/4 |
| Groups meeting entanglement criterion | 8/9 | 8/9 |

SmartSelect achieved above 94% fidelity in both
experiments. Its statistically supported advantage
over the worst-ranked control was reproduced.

The statistically supported advantage over the
random control mean was not reproduced.

Neither experiment established a statistically
supported advantage over the default or native
control under the implemented confidence procedure.

The replication's native and best groups used
the same physical qubits. Physical qubit selection
alone therefore cannot explain their difference.

These results do not establish universal
SmartSelect superiority.

## Verification

Use a compatible Python environment with the
dependencies listed in requirements.txt.

Install dependencies:

    python -m pip install -r requirements.txt

Verify the original experiment:

    python -I -B -X utf8 qnoid_public_verify_v020.py experiments/012 --experiment 012

Verify the replication:

    python -I -B -X utf8 qnoid_public_verify_v020.py experiments/012-R1 --experiment 012-R1

The verifier requires no IBM account, API token,
Qiskit installation or quantum hardware access.

It authenticates fixed evidence fingerprints and
independently reconstructs the scientific analysis
from the included raw measurements.

## Evidence publication policy

IBM job identifiers and backend names are retained
for scientific traceability.

IBM account instance identifiers, authentication
credentials and personal filesystem paths are
excluded from the intended public evidence.

The complete original evidence remains preserved
separately and unchanged.

## Limitations

- Fingerprints establish integrity relative to
  independently trusted reference fingerprints.
- The verifier does not independently authenticate
  physical quantum hardware origin.
- IBM job identifiers do not grant access to
  restricted provider records.
- Verifying derivation from the complete original
  evidence requires access to that private evidence.
- Confidence statements depend on the implemented
  statistical procedure and sampling assumptions.
- The confidence procedure is applied separately
  to each experiment, not jointly across both.
- Regression tests are targeted checks, not an
  exhaustive security audit.
- The regression receipt records previous testing;
  it is not a substitute for rerunning those tests.
- Clean-environment and cross-platform testing
  have not yet been completed.
- Blockchain anchoring remains pending.

This is a local release candidate.
Publication has not been authorised.
