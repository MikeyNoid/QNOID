# QuantumShield Order-11 Research Development Log

Date: 26 December 2026

## Research objective

Demonstrate, using the educational order-11 elliptic curve, the
potential of quantum computing to solve the Elliptic Curve
Discrete Logarithm Problem (ECDLP).

The research will compare quantum and classical approaches,
including correctness, computational resources and execution time.

## Architecture

SmartSelect:
- Selects mathematically valid circuit implementations.
- Evaluates physical connectivity and qubit mapping.
- Uses live IBM Quantum calibration when requested.
- Optimises hardware implementation and execution duration.

QuantumShield:
- Constructs and executes mathematical workloads.
- Receives compiled circuit recommendations from SmartSelect.
- Preserves mathematical and measurement verification.

## QS-SCO-073: Oracle verification

Curve: educational_order11

- 256 input combinations evaluated.
- 256 passed.
- Zero failed.
- Input registers preserved.
- Double application restored the original state.
- Oracle self-inverse property verified.

Evidence:
- oracle_verification.json
- truth_table_results.json

## QS-SCO-074: Initial SmartSelect comparison

The initial verification attempt failed, reporting 232 failures.

This result was not accepted as a successful verification.
Subsequent investigation led to the circuit-equivalence test.

## QS-SCO-075: Circuit equivalence

- Original circuit width: 12.
- Selected circuit width: 15.
- Workspace qubits: 3.
- Selected implementation: synth_mcx_n_dirty_m15.
- State fidelity: 0.9999999999971825.
- Workspace-zero probability: 0.9999999999964474.

Original and selected quantum states were verified as equivalent
in the reported simulation.

## QS-SCO-076: Live IBM hardware optimisation

Backend: ibm_fez

- Six synthesis implementations evaluated.
- Live IBM calibration used.
- Duration-aware selection enabled.
- Selected implementation: synth_mcx_n_dirty_m15.
- Logical width: 15.
- Compiled physical width: 156.
- Workspace: 3.
- Scheduled duration: 4402.392 microseconds.
- Physical edges: 15.
- Hardware jobs submitted: 0.

This was a live-calibration compilation exercise, not a
hardware execution or private-key recovery experiment.

## Evidence integrity

SHA-256 commitments have been preserved for QS-SCO-073,
QS-SCO-075 and QS-SCO-076.

The original evidence files are retained separately.

## Next milestone: QS-SCO-077

Develop a public-key-only order-11 ECDLP workload.

Requirements:

1. The private scalar must not be supplied to the recovery algorithm.
2. The public generator and public point are the available inputs.
3. QuantumShield must implement the mathematical recovery workload.
4. SmartSelect must optimise the hardware implementation.
5. Validate recovered results independently using classical
   elliptic-curve arithmetic.
6. Compare against a fair classical baseline.

The existing reference-key lookup experiment must not be
presented as a demonstration of public-key-only recovery.

## Final research objective

Establish what quantum computing can demonstrate against
conventional elliptic-curve cryptography, while honestly
reporting the limitations of a small educational curve.

Do not advance beyond order-11 until the complete experiment
and classical comparison have been demonstrated.
