# QNOID - Project Navigation Guide

**Project Guide** | [Architecture](ARCHITECTURE.md) | [Research](RESEARCH_INDEX.md) | [Evidence](EVIDENCE_INDEX.md) | [Software](SOFTWARE_INDEX.md)

---

Harnessing quantum computing for the Parano1d ecosystem.

## Project status

QNOID combines quantum computing research, hardware-aware
circuit optimisation, scientific verification and
blockchain-based evidence preservation.

This guide provides navigation without relocating existing
software, research files or historical evidence.

The original eight-phase roadmap remains unchanged.
Phase 5 remains in progress.

Development completed before the January 2027 hackathon
build period is disclosed as pre-existing development.

## 1. Current development

### QSmartSelect

Calibration-aware hardware selection and circuit compilation
for IBM Heron quantum processors.

- [QSmartSelect directory](../research/qsmartselect/)
- [Configuration](../research/qsmartselect/configuration.json)
- [Hardware selection](../research/qsmartselect/hardware/independent_optimizer.py)
- [Hardware handover](../research/qsmartselect/integration/hardware_handover.py)
- [Compilation handover](../research/qsmartselect/integration/compilation_handover.py)

QSmartSelect recommends suitable hardware resources,
physical qubit connectivity and compilation configurations.

### QuantumShield

QuantumShield develops mathematical research workloads
and investigates quantum implications for conventional
blockchain cryptography.

- [QuantumShield directory](../research/quantumshield/)
- [Existing research index](../research/quantumshield/QUANTUMSHIELD_RESEARCH_INDEX.md)
- [Heron mathematics](../research/quantumshield/heron_math/)
- [Heron mathematical configuration](../research/quantumshield/heron_math/configuration.json)
- [Prime-field arithmetic](../research/quantumshield/heron_math/prime_field/)
- [Elliptic curve mathematics](../research/quantumshield/heron_math/elliptic_curve/)
- [Quantum algorithm components](../research/quantumshield/heron_math/algorithms/)

## 2. Featured research

### Modulo-17 reversible elliptic curve mathematics

- [Research conclusions](../research/quantumshield/heron_math/MODULO_17_RESEARCH_CONCLUSIONS.md)
- [Report SHA-256 fingerprint](../research/quantumshield/heron_math/MODULO_17_RESEARCH_CONCLUSIONS.md.sha256)
- [Compilation and optimisation evidence](../research/quantumshield/heron_math/evidence/)

The research establishes validated mathematical components
and a foundational blueprint for investigating quantum
elliptic curve discrete logarithms.

End-to-end quantum algorithm validation and physical
private-key recovery remain outstanding.

### Comparative blockchain security research

- [Comparative research baseline](../research/quantumshield/00_research_overview/QUANTUMSHIELD_COMPARATIVE_BASELINE_v0.1.md)
- [Ethereum signature baseline](../research/quantumshield/01_ethereum_security/QS002_EXP001_ETHEREUM_SIGNATURE_BASELINE.md)

### Shor's algorithm research

- [Experiment 001](../research/quantumshield/05_QS001_shors_algorithm/experiment_001/QS001_EXP001_REPORT.md)
- [Experiment 002](../research/quantumshield/05_QS001_shors_algorithm/experiment_002/QS001_EXP002_SCIENTIFIC_REPORT.md)
- [Hardware analysis v2](../research/quantumshield/05_QS001_shors_algorithm/experiment_002/hardware_run_001/HARDWARE_ANALYSIS_v2.md)

## 3. Scientific experiments and evidence

- [December 2026 research update](../research/december_2026_update_v100/README.md)
- [Experiment 012 hardware evidence](../experiment_012_hardware/evidence/)
- [Five-replication scientific report](../research/december_2026_update_v100/experiment_012_five_replications/FIVE_RUN_SCIENTIFIC_REPORT.md)
- [Unified evidence release v0.2.0](../releases/unified_evidence_v020/)
- [Statistical research](../research/statistics_v020/)
- [Verification and regression tests](../tests/)

Evidence integrity and scientific validity are distinct.
Cryptographic fingerprints establish file integrity,
not scientific correctness by themselves.

## 4. Historical software and development

- [Original project README](../README.md)
- [Development log](development-log.md)
- [Original SmartSelect](../smartselect.py)
- [SmartSelect circuit optimiser](../research/smartselect_circuit_optimizer/README.md)
- [SmartSelect v0.4 source archive](../research/smartselect_v040_source_archive/)
- [Original QNOID verifier](../qnoid_verify.py)
- [Scientific verifier v0.3.0](../qnoid_science_verify_v030.py)
- [Historical elliptic curve framework](../research/quantumshield/software/QS002/ecdlp_framework/README.md)

Historical implementations remain available for
reproducibility, verification and development continuity.

## 5. Repository preservation policy

Existing file paths, source files, experimental records,
fingerprints and blockchain references are preserved.

Navigation improvements are additive.

No historical implementation is deleted or relocated
as part of this documentation initiative.

## 6. Research limitations

QNOID distinguishes between:

- Mathematical component validation.
- Numerical simulation.
- Hardware-target compilation.
- Physical quantum execution.
- Independently verifiable experimental evidence.

Theoretical cryptographic vulnerability does not establish
that production blockchain private keys can currently
be recovered using available quantum hardware.

---

QNOID - Project navigation guide.
