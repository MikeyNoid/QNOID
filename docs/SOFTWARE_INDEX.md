# QNOID - Software Index

[Project Guide](PROJECT_GUIDE.md) | [Architecture](ARCHITECTURE.md) | [Research](RESEARCH_INDEX.md) | [Evidence](EVIDENCE_INDEX.md) | **Software**

---

- [Project navigation](PROJECT_GUIDE.md)
- [System architecture](ARCHITECTURE.md)
- [Research index](RESEARCH_INDEX.md)
- [Scientific evidence index](EVIDENCE_INDEX.md)

## 1. Software organisation

QNOID maintains current research implementations
alongside historical software required for scientific
reproducibility and evidence verification.

This index distinguishes development roles without
moving, renaming or deleting existing software.

## 2. Current development: QSmartSelect

QSmartSelect is the hardware-aware selection and
compilation research module targeting IBM Heron.

Its responsibilities include hardware calibration,
physical connectivity, qubit selection, compilation
and hardware recommendation handover.

- [QSmartSelect directory](../research/qsmartselect/)
- [Configuration](../research/qsmartselect/configuration.json)
- [Public facade](../research/qsmartselect/smartselect.py)
- [Hardware selector](../research/qsmartselect/hardware/independent_optimizer.py)
- [Hardware handover](../research/qsmartselect/integration/hardware_handover.py)
- [Compilation handover](../research/qsmartselect/integration/compilation_handover.py)
- [Compiler](../research/qsmartselect/optimization/compiler.py)

QSmartSelect remains under development.
The presence of a source file does not establish
that every inherited execution pathway is supported.

## 3. Current development: QuantumShield

QuantumShield owns mathematical workloads and
quantum cryptographic security research.

The Heron mathematical programme is developed
separately from historical arithmetic implementations.

- [QuantumShield directory](../research/quantumshield/)
- [Research index](../research/quantumshield/QUANTUMSHIELD_RESEARCH_INDEX.md)
- [Heron mathematical source](../research/quantumshield/heron_math/)
- [Mathematical configuration](../research/quantumshield/heron_math/configuration.json)
- [Research conclusions](../research/quantumshield/heron_math/MODULO_17_RESEARCH_CONCLUSIONS.md)

### Heron mathematical source inventory

- [algorithms/fourier_transform.py](../research/quantumshield/heron_math/algorithms/fourier_transform.py)
- [algorithms/register_preparation.py](../research/quantumshield/heron_math/algorithms/register_preparation.py)
- [arithmetic/full_adder.py](../research/quantumshield/heron_math/arithmetic/full_adder.py)
- [arithmetic/ripple_adder.py](../research/quantumshield/heron_math/arithmetic/ripple_adder.py)
- [elliptic_curve/affine_coordinates.py](../research/quantumshield/heron_math/elliptic_curve/affine_coordinates.py)
- [elliptic_curve/affine_curve.py](../research/quantumshield/heron_math/elliptic_curve/affine_curve.py)
- [elliptic_curve/affine_slope.py](../research/quantumshield/heron_math/elliptic_curve/affine_slope.py)
- [elliptic_curve/controlled_translation.py](../research/quantumshield/heron_math/elliptic_curve/controlled_translation.py)
- [elliptic_curve/optimised_affine_slope.py](../research/quantumshield/heron_math/elliptic_curve/optimised_affine_slope.py)
- [elliptic_curve/point_addition.py](../research/quantumshield/heron_math/elliptic_curve/point_addition.py)
- [elliptic_curve/point_classification.py](../research/quantumshield/heron_math/elliptic_curve/point_classification.py)
- [elliptic_curve/point_encoding.py](../research/quantumshield/heron_math/elliptic_curve/point_encoding.py)
- [elliptic_curve/scalar_multiplication.py](../research/quantumshield/heron_math/elliptic_curve/scalar_multiplication.py)
- [elliptic_curve/slope_inputs.py](../research/quantumshield/heron_math/elliptic_curve/slope_inputs.py)
- [prime_field/modular_addition.py](../research/quantumshield/heron_math/prime_field/modular_addition.py)
- [prime_field/modular_doubling.py](../research/quantumshield/heron_math/prime_field/modular_doubling.py)
- [prime_field/modular_inversion.py](../research/quantumshield/heron_math/prime_field/modular_inversion.py)
- [prime_field/modular_multiplication.py](../research/quantumshield/heron_math/prime_field/modular_multiplication.py)
- [prime_field/modular_squaring.py](../research/quantumshield/heron_math/prime_field/modular_squaring.py)
- [prime_field/optimised_inversion.py](../research/quantumshield/heron_math/prime_field/optimised_inversion.py)
- [prime_field/optimised_multiplication.py](../research/quantumshield/heron_math/prime_field/optimised_multiplication.py)
- [primitives/logical_and.py](../research/quantumshield/heron_math/primitives/logical_and.py)


## 4. Integration software

QuantumShield defines mathematical workload
requirements and consumes hardware recommendations
from QSmartSelect.

- [QuantumShield integration bridge](../research/quantumshield/software/QS002/ecdlp_framework/integration/qsmartselect_bridge.py)
- [QSmartSelect hardware handover](../research/qsmartselect/integration/hardware_handover.py)
- [QSmartSelect compilation handover](../research/qsmartselect/integration/compilation_handover.py)

Hardware recommendation and compilation integration
have been tested. Complete physical execution of
the modulo-17 algorithm remains outstanding.

## 5. Historical SmartSelect implementations

These implementations remain preserved for
development continuity, controlled experimentation
and reproducibility.

- [Original SmartSelect](../smartselect.py)
- [SmartSelect v0.2](../smartselect_v02.py)
- [SmartSelect v0.2.1](../smartselect_v021.py)
- [SmartSelect v0.2.2](../smartselect_v022.py)
- [SmartSelect v0.3.0](../smartselect_v030.py)
- [SmartSelect v0.4 source archive](../research/smartselect_v040_source_archive/)
- [Original circuit optimisation research](../research/smartselect_circuit_optimizer/README.md)

### SmartSelect v0.4 root software

- [smartselect_v040_bound_storage.py](../smartselect_v040_bound_storage.py)
- [smartselect_v040_bundle.py](../smartselect_v040_bundle.py)
- [smartselect_v040_cli.py](../smartselect_v040_cli.py)
- [smartselect_v040_compatibility.py](../smartselect_v040_compatibility.py)
- [smartselect_v040_controller.py](../smartselect_v040_controller.py)
- [smartselect_v040_core.py](../smartselect_v040_core.py)
- [smartselect_v040_evidence_authorization.py](../smartselect_v040_evidence_authorization.py)
- [smartselect_v040_evidence_storage.py](../smartselect_v040_evidence_storage.py)
- [smartselect_v040_execution.py](../smartselect_v040_execution.py)
- [smartselect_v040_execution_binding.py](../smartselect_v040_execution_binding.py)
- [smartselect_v040_execution_storage.py](../smartselect_v040_execution_storage.py)
- [smartselect_v040_final_controller.py](../smartselect_v040_final_controller.py)
- [smartselect_v040_final_recovery.py](../smartselect_v040_final_recovery.py)
- [smartselect_v040_foundation.py](../smartselect_v040_foundation.py)
- [smartselect_v040_hardware_descriptor.py](../smartselect_v040_hardware_descriptor.py)
- [smartselect_v040_hardware_evidence.py](../smartselect_v040_hardware_evidence.py)
- [smartselect_v040_hardware_preview.py](../smartselect_v040_hardware_preview.py)
- [smartselect_v040_hardware_session.py](../smartselect_v040_hardware_session.py)
- [smartselect_v040_integrated_controller.py](../smartselect_v040_integrated_controller.py)
- [smartselect_v040_plan.py](../smartselect_v040_plan.py)
- [smartselect_v040_planning_pathway.py](../smartselect_v040_planning_pathway.py)
- [smartselect_v040_presubmission.py](../smartselect_v040_presubmission.py)
- [smartselect_v040_recovery.py](../smartselect_v040_recovery.py)
- [smartselect_v040_results.py](../smartselect_v040_results.py)
- [smartselect_v040_scientific_planning.py](../smartselect_v040_scientific_planning.py)
- [smartselect_v040_session.py](../smartselect_v040_session.py)
- [smartselect_v040_session_record.py](../smartselect_v040_session_record.py)
- [smartselect_v040_software_inventory.py](../smartselect_v040_software_inventory.py)
- [smartselect_v040_storage.py](../smartselect_v040_storage.py)
- [smartselect_v040_submission_state.py](../smartselect_v040_submission_state.py)


## 6. Scientific verification software

- [qnoid_execution_guard.py](../qnoid_execution_guard.py)
- [qnoid_fingerprint_dependencies.py](../qnoid_fingerprint_dependencies.py)
- [qnoid_historical_launcher.py](../qnoid_historical_launcher.py)
- [qnoid_historical_runner.py](../qnoid_historical_runner.py)
- [qnoid_paths.py](../qnoid_paths.py)
- [qnoid_science_verify.py](../qnoid_science_verify.py)
- [qnoid_science_verify_v020.py](../qnoid_science_verify_v020.py)
- [qnoid_science_verify_v021.py](../qnoid_science_verify_v021.py)
- [qnoid_science_verify_v022.py](../qnoid_science_verify_v022.py)
- [qnoid_science_verify_v030.py](../qnoid_science_verify_v030.py)
- [qnoid_statistics_prototype.py](../qnoid_statistics_prototype.py)
- [qnoid_statistics_v010.py](../qnoid_statistics_v010.py)
- [qnoid_statistics_verify_v020.py](../qnoid_statistics_verify_v020.py)
- [qnoid_verify.py](../qnoid_verify.py)


## 7. Historical QuantumShield software

- [Historical ECDLP framework](../research/quantumshield/software/QS002/ecdlp_framework/README.md)
- [Order-11 development log](../research/quantumshield/ORDER11_DEVELOPMENT_LOG.md)
- [Experiment 006B research](../research/quantumshield/software/QS002/experiment_006B/QS006B_RESEARCH_REPORT.md)
- [Experiment 006C research](../research/quantumshield/software/QS002/experiment_006C/QS006C_RESEARCH_REPORT.md)

Historical mathematical implementations remain
distinct from the new Heron mathematical programme.

## 8. Testing and execution infrastructure

- [Verification and regression tests](../tests/)
- [Experiment 012 execution infrastructure](../experiment_012_hardware/execution/)
- [Statistical research](../research/statistics_v020/)
- [Unified evidence release](../releases/unified_evidence_v020/)

Software should be executed using the appropriate
documented environment and version-specific
instructions.

This index is not an execution authorisation,
dependency installation guide or compatibility
certification.

## 9. Software preservation policy

Existing software paths, historical implementations,
fingerprints and verification dependencies remain
preserved.

Historical software is not automatically obsolete
merely because newer research modules exist.

This index is additive documentation.

The original eight-phase roadmap remains unchanged.
Phase 5 remains in progress.

Pre-hackathon development is disclosed.

## 10. Dashboard Universal Evidence Verifier

The browser-based [verification engine](../dashboard/src/verification/verificationEngine.ts)
checks registered research archives and individual required members
against trusted SHA-256 fingerprints.

The dashboard Software Library links existing scientific software
sources without representing every historical source as a packaged
or independently certified release.

The standalone Universal Evidence Verification Software v1.0.0
remains planned.

See [Universal Evidence Verification](UNIVERSAL_EVIDENCE_VERIFICATION.md).
