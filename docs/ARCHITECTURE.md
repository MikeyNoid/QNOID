# QNOID - System Architecture

[Project Guide](PROJECT_GUIDE.md) | **Architecture** | [Research](RESEARCH_INDEX.md) | [Evidence](EVIDENCE_INDEX.md) | [Software](SOFTWARE_INDEX.md)

---

[Return to project navigation](PROJECT_GUIDE.md)

## 1. Architectural purpose

QNOID integrates quantum computing research,
hardware-aware optimisation, scientific verification
and blockchain evidence preservation.

The architecture separates mathematical development,
hardware selection, physical execution and evidence
verification into distinct responsibilities.

This document describes the intended integrated
architecture and distinguishes existing capabilities
from outstanding research objectives.

## 2. QSmartSelect

QSmartSelect is the current hardware-aware selection
and compilation research module.

Its responsibilities include:

- IBM Heron hardware calibration assessment.
- Heavy-hex physical connectivity assessment.
- Physical qubit region selection.
- Fractional-gate target support.
- Calibration-aware compilation recommendations.
- Interaction-aware layout research.
- Hardware recommendation handover.
- Native instruction validation.

QSmartSelect does not own QuantumShield's
cryptographic mathematical workloads.

### Implementation

- [QSmartSelect source](../research/qsmartselect/)
- [Configuration](../research/qsmartselect/configuration.json)
- [Hardware selection](../research/qsmartselect/hardware/independent_optimizer.py)
- [Hardware handover](../research/qsmartselect/integration/hardware_handover.py)
- [Compilation handover](../research/qsmartselect/integration/compilation_handover.py)

## 3. QuantumShield

QuantumShield owns mathematical workloads and
cryptographic research.

Its research includes:

- Conventional blockchain signature security.
- Shor's algorithm research.
- Reversible prime-field arithmetic.
- Reversible elliptic curve mathematics.
- Quantum Fourier processing.
- Quantum discrete logarithm research.
- Comparative post-quantum security investigation.

QuantumShield supplies workload requirements to
QSmartSelect and consumes hardware recommendations.

The intended execution pathway is for QuantumShield
to execute approved mathematical workloads on
suitable IBM quantum hardware.

### Implementation

- [QuantumShield research](../research/quantumshield/)
- [Research index](../research/quantumshield/QUANTUMSHIELD_RESEARCH_INDEX.md)
- [Heron mathematics](../research/quantumshield/heron_math/)
- [Mathematical research conclusions](../research/quantumshield/heron_math/MODULO_17_RESEARCH_CONCLUSIONS.md)

## 4. Integration pathway

The intended integrated workflow is:

1. QuantumShield defines a mathematical workload.
2. QSmartSelect assesses hardware requirements.
3. QSmartSelect recommends physical qubits and layout.
4. Hardware-target compilation is performed.
5. Compiled instructions and resources are assessed.
6. Physical execution requires explicit approval.
7. Raw measurements and provenance are preserved.
8. Scientific verification evaluates the results.
9. Cryptographic fingerprints establish file integrity.
10. Selected evidence may be anchored on Parano1d.

Hardware recommendation and compilation integration
have been tested without submitting additional
hardware jobs during the relevant integration stages.

Complete end-to-end execution of the modulo-17
quantum discrete logarithm algorithm remains outstanding.

## 5. Original SmartSelect research

The original SmartSelect programme remains preserved.

It provides historical calibration-aware quantum
experiment selection, controlled scientific experiments,
execution infrastructure and evidence management.

QSmartSelect is a distinct development module and does
not replace or invalidate preserved SmartSelect evidence.

- [Original SmartSelect](../smartselect.py)
- [Circuit optimisation research](../research/smartselect_circuit_optimizer/)
- [SmartSelect v0.4 archive](../research/smartselect_v040_source_archive/)
- [Experiment 012 evidence](../experiment_012_hardware/evidence/)

## 6. Scientific verification

Scientific verification is separate from mathematical
execution and hardware selection.

It evaluates recorded measurements, statistical
analysis and experimental consistency.

Cryptographic verification checks evidence integrity.

- [Original verifier](../qnoid_verify.py)
- [Scientific verifier v0.3.0](../qnoid_science_verify_v030.py)
- [Statistical research](../research/statistics_v020/)
- [Verification tests](../tests/)
- [Unified evidence release](../releases/unified_evidence_v020/)

## 7. Blockchain evidence anchoring

Parano1d provides the blockchain environment for
tamper-evident research evidence commitments.

Cryptographic evidence commitments can establish
integrity relative to a preserved fingerprint.

They do not independently prove that a scientific
claim is correct or that measurements originated
from genuine quantum hardware.

- [Historical blockchain integration documentation](../README.md)

## 8. Hardware limitations

Physical qubit availability alone does not establish
the feasibility of a quantum computation.

Circuit depth, native gate decomposition, routing,
gate errors and decoherence must also be considered.

The modulo-17 mathematical research provides
validated components but has not demonstrated
physical quantum private-key recovery.

## 9. Development governance

The original eight-phase roadmap remains unchanged.
Phase 5 remains in progress.

Pre-hackathon development is disclosed.

Existing software paths, historical evidence,
fingerprints and verification dependencies remain
preserved.

This architecture guide is additive documentation,
not a software redesign or file migration.

## 10. Universal evidence verification interface

The public dashboard connects research publications and evidence
NFTs to a shared catalogue of complete evidence packages.

The browser checks the complete ZIP and its expected members,
returns a binary public verdict and offers the checked bytes for
download only when all required evidence matches.

The website delivery trust model remains distinct from independent
blockchain authentication and independently trusted offline
verification.

See [Universal Evidence Verification](UNIVERSAL_EVIDENCE_VERIFICATION.md)
for architecture and limitations.
