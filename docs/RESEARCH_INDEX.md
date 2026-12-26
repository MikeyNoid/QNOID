# QNOID - Research Index

[Project Guide](PROJECT_GUIDE.md) | [Architecture](ARCHITECTURE.md) | **Research** | [Evidence](EVIDENCE_INDEX.md) | [Software](SOFTWARE_INDEX.md)

---

- [Project navigation](PROJECT_GUIDE.md)
- [System architecture](ARCHITECTURE.md)

## 1. Research programme

QNOID investigates quantum computing performance,
hardware-aware optimisation, blockchain cryptographic
security and verifiable scientific evidence.

This index provides navigation across existing
research without modifying historical records.

## 2. SmartSelect experimental research

Research into calibration-aware physical qubit
selection, controlled quantum experiments and
statistical assessment.

- [Historical experimental documentation](../README.md)
- [December 2026 research update](../research/december_2026_update_v100/README.md)
- [Experiment 012 hardware evidence](../experiment_012_hardware/evidence/)
- [Five-replication research report](../research/december_2026_update_v100/experiment_012_five_replications/FIVE_RUN_SCIENTIFIC_REPORT.md)
- [Statistical research](../research/statistics_v020/)

## 3. Quantum circuit optimisation

Research into circuit synthesis, native gate
decomposition, workspace requirements and
hardware-aware compilation.

- [Original circuit optimisation research](../research/smartselect_circuit_optimizer/README.md)
- [Original optimisation source](../research/smartselect_circuit_optimizer/)
- [QSmartSelect hardware research](../research/qsmartselect/)
- [QSmartSelect configuration](../research/qsmartselect/configuration.json)

QSmartSelect is a distinct development module
targeting IBM Heron hardware.

## 4. QuantumShield comparative security research

- [QuantumShield research index](../research/quantumshield/QUANTUMSHIELD_RESEARCH_INDEX.md)
- [Comparative security baseline](../research/quantumshield/00_research_overview/QUANTUMSHIELD_COMPARATIVE_BASELINE_v0.1.md)
- [Ethereum signature baseline](../research/quantumshield/01_ethereum_security/QS002_EXP001_ETHEREUM_SIGNATURE_BASELINE.md)
- [Elliptic curve research report](../research/quantumshield/01_ethereum_security/experiment_004_quantum_ecdslp/QS002_EXP004_RESEARCH_REPORT.md)
- [Reversible quantum oracle foundation](../research/quantumshield/01_ethereum_security/experiment_005_reversible_quantum_oracle/FRAMEWORK_FOUNDATION.md)

## 5. Shor's algorithm research

- [Experiment 001 report](../research/quantumshield/05_QS001_shors_algorithm/experiment_001/QS001_EXP001_REPORT.md)
- [Experiment 002 scientific report](../research/quantumshield/05_QS001_shors_algorithm/experiment_002/QS001_EXP002_SCIENTIFIC_REPORT.md)
- [Original hardware analysis](../research/quantumshield/05_QS001_shors_algorithm/experiment_002/hardware_run_001/HARDWARE_ANALYSIS.md)
- [Hardware analysis v2](../research/quantumshield/05_QS001_shors_algorithm/experiment_002/hardware_run_001/HARDWARE_ANALYSIS_v2.md)

## 6. Historical elliptic curve research

- [Order-11 development log](../research/quantumshield/ORDER11_DEVELOPMENT_LOG.md)
- [ECDLP framework](../research/quantumshield/software/QS002/ecdlp_framework/README.md)
- [Experiment 006B report](../research/quantumshield/software/QS002/experiment_006B/QS006B_RESEARCH_REPORT.md)
- [Experiment 006C report](../research/quantumshield/software/QS002/experiment_006C/QS006C_RESEARCH_REPORT.md)

These historical implementations remain preserved
separately from the new Heron mathematical programme.

## 7. Heron mathematical research

### Modulo-17 programme

- [Research conclusions](../research/quantumshield/heron_math/MODULO_17_RESEARCH_CONCLUSIONS.md)
- [Research report fingerprint](../research/quantumshield/heron_math/MODULO_17_RESEARCH_CONCLUSIONS.md.sha256)
- [Research configuration](../research/quantumshield/heron_math/configuration.json)

The mathematical programme includes:

- Reversible logical primitives.
- Reversible binary arithmetic.
- Modular addition and multiplication.
- Modular squaring and inversion.
- Elliptic curve point classification.
- Reversible elliptic curve point addition.
- Controlled point translation.
- Scalar multiplication.
- Quantum Fourier transformation.
- Quantum register preparation.

### Mathematical source

- [Logical primitives](../research/quantumshield/heron_math/primitives/)
- [Arithmetic](../research/quantumshield/heron_math/arithmetic/)
- [Prime-field mathematics](../research/quantumshield/heron_math/prime_field/)
- [Elliptic curve mathematics](../research/quantumshield/heron_math/elliptic_curve/)
- [Quantum algorithm components](../research/quantumshield/heron_math/algorithms/)

### Compilation research

- [Heron compilation evidence](../research/quantumshield/heron_math/evidence/)

Reported native compilation results for the
modulo-17 multiplication workload:

| Metric | Baseline | Optimised layout |
| --- | ---: | ---: |
| Native entangling gates | 42,784 | 17,174 |
| Total instructions | 158,944 | 64,288 |
| Circuit depth | 74,343 | 30,415 |

These are hardware-target compilation results,
not physical execution measurements.

The results concern the multiplication workload,
not the complete elliptic curve algorithm.

## 8. Outstanding research

The modulo-17 mathematical components provide a
foundation for further quantum discrete logarithm
research.

Outstanding objectives include:

- Complete end-to-end algorithm integration.
- Smaller elliptic curve hardware demonstrations.
- Physical execution and scientific verification.
- Assessment of hardware noise and feasibility.
- Further comparative post-quantum security research.

Production blockchain private-key recovery has
not been demonstrated.

## 9. Scientific evidence and reproducibility

- [Unified evidence release](../releases/unified_evidence_v020/)
- [Verification and regression tests](../tests/)
- [Scientific verifier v0.3.0](../qnoid_science_verify_v030.py)
- [Development log](development-log.md)

Mathematical validation, simulation, compilation,
physical execution and evidence integrity are
distinct forms of research evidence.

## 10. Development status

The original eight-phase roadmap remains unchanged.
Phase 5 remains in progress.

Development completed before the January 2027
hackathon build period is disclosed as pre-existing
development.

This index is additive documentation and does not
alter historical research or scientific conclusions.
