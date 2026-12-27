# QNOID QuantumShield

## F11 Reversible Elliptic Curve Arithmetic

### Scientific Research Report

**Research reference:** QS-HERON-052

**Publication version:** 1.0.0

**Research status:** Mathematical development complete.

**Execution status:** Ideal mathematical simulation.

**Stay Parano1d. Verify Everything.**

---

## 1. Abstract

This research develops and validates a reversible elliptic curve arithmetic architecture over the prime field F11, extending the earlier QNOID QuantumShield F17 educational research.

The architecture integrates reversible prime-field arithmetic, canonical point encoding, complete elliptic curve point addition, controlled point translation, scalar multiplication and exact order-seven Fourier mathematics.

The final integrated circuit contains 80 logical qubits, 151525 abstract logical gates and logical depth 135822. Ideal sparse complex-amplitude simulation confirms seven equally weighted scalar-point components, clean arithmetic workspace and successful inverse integration.

The work establishes coherent fixed-generator arithmetic on a synthetic educational curve. It does not establish complete elliptic curve discrete-log recovery, production cryptographic vulnerability or physical quantum hardware performance.

## 2. Research objectives

- Preserve the original F17 research.
- Develop a smaller reversible prime-field architecture.
- Implement arithmetic without scalar-output lookup tables.
- Validate complete elliptic curve arithmetic.
- Preserve coherent amplitudes and relative phases.
- Restore arithmetic workspace after computation.
- Establish reproducible, fingerprinted research evidence.
- Separate mathematical validity from hardware performance.

## 3. Mathematical parameters

| Parameter | Value |
|---|---|
| Prime field | F11 |
| Field modulus | 11 |
| Curve coefficient a | 2 |
| Curve coefficient b | 7 |
| Generator | (6, 2) |
| Generator order | 7 |
| Coordinate width | 4 bits |
| Scalar register width | 3 qubits |
| Canonical point width | 9 qubits |
| Canonical infinity encoding | 256 |

Curve equation:

`y^2 = x^3 + 2x + 7 (mod 11)`

The selected curve is nonsingular and has seven group elements, including the point at infinity.

## 4. Mathematical architecture

### 4.1 Prime-field arithmetic

The reversible arithmetic foundation consists of modular addition, doubling, multiplication, squaring and inversion.

Multiplication uses controlled modular additions and reversible doubling, followed by inverse doubling to restore the original operand.

Inversion uses Fermat exponentiation with exponent nine. Zero is handled using the explicitly defined zero-output convention rather than being treated as a mathematically invertible field element.

### 4.2 Elliptic curve arithmetic

Canonical point encoding distinguishes finite curve points from the point at infinity.

Point classification separates ordinary addition, doubling, opposite points, first-point infinity, second-point infinity and both-point infinity.

Slope-input construction, reversible division and affine-coordinate calculations provide the arithmetic foundation for complete point addition.

Controlled translation uses compute, swap and inverse-translation techniques to restore temporary point registers and shared workspace.

### 4.3 Scalar multiplication

The fixed-generator scalar multiplication circuit uses three controlled translations corresponding to public generator multiples G, 2G and 4G.

Its mathematical transformation is:

`|k,P,0> -> |k,P+kG,0>`

Public generator multiples are calculated during circuit construction. Scalar-output lookup tables are not used to implement the arithmetic.

### 4.4 Exact Fourier mathematics

The seven-dimensional Fourier transformation is embedded inside an eight-dimensional quantum register, leaving computational state seven unchanged.

`F7[j,k] = exp(2*pi*i*j*k/7)/sqrt(7)`

`U8 = diag(F7, 1)`

The Fourier operation is represented by an abstract UnitaryGate. Its matrix is numerically represented using floating-point arithmetic.

The transform prepares seven equal positive real amplitudes from the zero state, while the unused eighth computational state remains unpopulated.

## 5. Validation methodology

The research uses complementary validation methods appropriate to each mathematical component.

- Classical mathematical reference calculations.
- Exhaustive valid-domain basis-state checks.
- Sampled general-accumulator checks where identified.
- Forward and inverse reversible transformations.
- Operand preservation and workspace restoration.
- Exact phase-free permutation-gate interpretation.
- Dense complex statevector simulation for smaller circuits.
- Sparse complex-amplitude simulation for larger circuits.
- Fourier matrix unitarity and operator validation.
- Relative phase and amplitude comparisons.
- SHA-256 software and evidence integrity checks.

The sparse permutation interpreter was previously cross-validated against dense Qiskit Statevector simulation on four smaller arithmetic components.

The integrated interpreter additionally supports the validated three-qubit Fourier unitary. It does not constitute a general-purpose quantum simulator or a physical noise model.

## 6. Component resource results

| Component | Qubits | Depth | Gates | Status |
|---|---:|---:|---:|---|
| Modular addition | 12 | 90 | 115 | PASS |
| Modular doubling | 6 | 16 | 18 | PASS |
| Modular multiplication | 16 | 535 | 568 | PASS |
| Modular squaring | 16 | 537 | 576 | PASS |
| Modular inversion | 28 | 3723 | 4024 | PASS |
| Classical elliptic curve reference | - | - | - | PASS |
| Canonical point encoding | - | - | - | PASS |
| Point classification | 32 | 15 | 64 | PASS |
| Slope inputs | 52 | 1824 | 2196 | PASS |
| Optimised affine slope division | 36 | 7972 | 8616 | PASS |
| Affine coordinates | 36 | 1506 | 1727 | PASS |
| Complete point addition | 77 | 22634 | 25242 | PASS |
| Controlled point translation | 78 | 45275 | 50507 | PASS |
| Scalar multiplication | 80 | 135821 | 151523 | PASS |
| Exact order-7 Fourier mathematics | 3 | 1 | 1 | PASS |
| Uniform quantum register preparation | 3 | 1 | 1 | PASS |
| Integrated coherent arithmetic | 80 | 135822 | 151525 | PASS |

All 17 planned mathematical milestones have reported successful validation. The classical reference and point-encoding entries do not represent single comparable circuit resource profiles.

## 7. Detailed component validation

### 7.1 Modular addition

Research step: QS-HERON-036

Validation status: PASS

Evidence provenance: Transcribed previously reported terminal results

- Basis cases: 121
- Prototype coherent trials: 17

### 7.2 Modular doubling

Research step: QS-HERON-037

Validation status: PASS

Evidence provenance: Transcribed previously reported terminal results

- Basis cases: 11
- Prototype coherent trials: 17

### 7.3 Modular multiplication

Research step: QS-HERON-038

Validation status: PASS

Evidence provenance: Transcribed previously reported terminal results

- Forward cases: 1331
- Inverse cases: 1331
- Prototype coherent trials: 17

### 7.4 Modular squaring

Research step: QS-HERON-039

Validation status: PASS

Evidence provenance: Transcribed previously reported terminal results

- Forward cases: 121
- Inverse cases: 121
- Prototype coherent trials: 5

### 7.5 Modular inversion

Research step: QS-HERON-040

Validation status: PASS

Evidence provenance: Transcribed previously reported terminal results

- Forward cases: 121
- Inverse cases: 121
- Prototype sparse coherent trials: 5

### 7.6 Classical elliptic curve reference

Research step: QS-HERON-042

Validation status: PASS

Evidence provenance: Transcribed previously reported terminal results

- Canonical points: 7
- Curve order: 7

### 7.7 Canonical point encoding

Research step: QS-HERON-042

Validation status: PASS

Evidence provenance: Transcribed previously reported terminal results

- Controlled xor basis cases: 7168
- Invalid encodings: 505
- Point width: 9
- Valid encodings: 7

### 7.8 Point classification

Research step: QS-HERON-043

Validation status: PASS

Evidence provenance: Transcribed previously reported terminal results

- Forward cases: 3136
- Inverse cases: 3136

### 7.9 Slope inputs

Research step: QS-HERON-044

Validation status: PASS

Evidence provenance: Transcribed previously reported terminal results

- Forward cases: 12544
- Inverse cases: 12544

### 7.10 Optimised affine slope division

Research step: QS-HERON-045

Validation status: PASS

Evidence provenance: Transcribed previously reported terminal results

- Forward cases: 1331
- Inverse cases: 1331

### 7.11 Affine coordinates

Research step: QS-HERON-046

Validation status: PASS

Evidence provenance: Transcribed previously reported terminal results

- Sampled general accumulator cases: 121
- Zero output accumulator cases: 14641

### 7.12 Complete point addition

Research step: QS-HERON-047

Validation status: PASS

Evidence provenance: Transcribed previously reported terminal results

- Direct forward cases: 539
- Direct inverse cases: 539
- Structure derived forward cases: 25088
- Structure derived inverse cases: 25088

### 7.13 Controlled point translation

Research step: QS-HERON-048

Validation status: PASS

Evidence provenance: Transcribed previously reported terminal results

- Forward cases: 98
- Inverse cases: 98
- Resource profile public point: [6, 2]

### 7.14 Scalar multiplication

Research step: QS-HERON-049

Validation status: PASS

Evidence provenance: Transcribed previously reported terminal results

- Forward cases: 56
- Inverse cases: 56

### 7.15 Exact order-7 Fourier mathematics

Research step: QS-HERON-050

Validation status: PASS

Evidence provenance: Transcribed previously reported terminal results

- Matrix entries validated: 128
- Permanent complex transformations: 16
- Prototype complex transformations: 64
- Prototype inverse roundtrips: 64

### 7.16 Uniform quantum register preparation

Research step: QS-HERON-050

Validation status: PASS

Evidence provenance: Transcribed previously reported terminal results

- Active states: 7
- Excluded state probability: 0.0

### 7.17 Integrated coherent arithmetic

Research step: QS-HERON-051

Validation status: PASS

Evidence provenance: Permanent integration evidence JSON

- Coherent output components: 7
- Fidelity: 0.9999999999999993
- Inverse roundtrip error: 7.722150341911882e-16
- Maximum amplitude error: 0.0
- Workspace leakage: 0.0

Directly executed gate-level checks, structure-derived checks and sampled checks are reported separately. They must not be combined into a misleading total experiment count.

## 8. Historical F17 resource comparison

| Component | F17 qubits | F11 qubits | Qubit reduction | Depth reduction | Gate reduction |
|---|---:|---:|---:|---:|---:|
| Modular addition | 14 | 12 | 14.29% | 15.09% | 9.45% |
| Modular doubling | 7 | 6 | 14.29% | 23.81% | 18.18% |
| Modular multiplication | 19 | 16 | 15.79% | 31.32% | 29.96% |
| Modular squaring | 19 | 16 | 15.79% | 31.24% | 29.84% |
| Modular inversion | 39 | 28 | 28.21% | 46.49% | 45.32% |
| Point classification | 38 | 32 | 15.79% | 0.00% | 15.79% |
| Slope inputs | 63 | 52 | 17.46% | 43.79% | 40.94% |
| Complete point addition | 98 | 77 | 21.43% | 43.44% | 41.63% |
| Controlled point translation | 99 | 78 | 21.21% | 43.43% | 41.62% |
| Scalar multiplication | 103 | 80 | 22.33% | 66.06% | 64.97% |

These comparisons involve different mathematical problem sizes and implementations. They are not same-problem optimisation benchmarks.

The resource reductions cannot be attributed exclusively to any single arithmetic technique or hardware optimisation.

## 9. Integrated coherent arithmetic

| Resource | Value |
|---|---:|
| Scalar register | 3 |
| Point register | 9 |
| Shared workspace | 68 |
| Total logical qubits | 80 |
| Logical depth | 135822 |
| Logical gates | 151525 |

The integrated circuit prepares the uniform scalar register, prepares canonical infinity and applies reversible fixed-generator scalar multiplication.

The resulting ideal quantum state is a coherent superposition of seven scalar-point pairs.

### 9.1 Integrated output distribution

| Scalar | Curve point | Encoding | Real amplitude | Imaginary amplitude | Probability |
|---:|---|---:|---:|---:|---:|
| 0 | Infinity | 256 | 0.3779644730092272 | 0.0000000000000000 | 0.1428571428571428 |
| 1 | (6, 2) | 38 | 0.3779644730092272 | 0.0000000000000000 | 0.1428571428571428 |
| 2 | (10, 9) | 154 | 0.3779644730092272 | 0.0000000000000000 | 0.1428571428571428 |
| 3 | (7, 10) | 167 | 0.3779644730092272 | 0.0000000000000000 | 0.1428571428571428 |
| 4 | (7, 1) | 23 | 0.3779644730092272 | 0.0000000000000000 | 0.1428571428571428 |
| 5 | (10, 2) | 42 | 0.3779644730092272 | 0.0000000000000000 | 0.1428571428571428 |
| 6 | (6, 9) | 150 | 0.3779644730092272 | 0.0000000000000000 | 0.1428571428571428 |
| 7 | Excluded | - | 0 | 0 | 0 |

### 9.2 Integrated numerical validation

| Metric | Result |
|---|---:|
| Excluded scalar probability | 0.0 |
| Fidelity | 0.9999999999999993 |
| Inverse roundtrip error | 7.722150341911882e-16 |
| Maximum amplitude error | 0.0 |
| Norm error | 3.3306690738754696e-16 |
| Restored state leakage | 1.1792950531969142e-30 |
| Restored zero probability | 0.9999999999999993 |
| Unexpected output probability | 0.0 |
| Workspace leakage | 0.0 |

The inverse integrated circuit restores the initial zero state within numerical tolerance. Reported fidelities are ideal simulation values, not experimentally measured hardware fidelities.

## 10. Hardware research status

The complete F11 integrated arithmetic circuit has not been compiled into native IBM Heron instructions or executed on physical hardware.

An earlier isolated modular-addition comparison used the fractional-gate IBM Fez target. That compilation evidence is separate from the integrated arithmetic results reported here.

The next hardware research stage will use QSmartSelect for calibration-aware hardware and connectivity selection, with QuantumShield retaining responsibility for mathematical workloads.

Native compilation, physical execution and measured hardware performance require separate evidence and validation.

## 11. Scientific limitations

- Component results are consolidated from reported terminal summaries.
- Permanent integration metrics are read from fingerprinted evidence.
- This consolidation does not independently rerun component simulations.
- F11 and F17 represent different mathematical problem sizes.
- Resource reductions are not same-problem optimisation benchmarks.
- Logical gates and depth are not native hardware resources.
- The Fourier UnitaryGate is an abstract mathematical operation.
- No complete discrete-log recovery algorithm is demonstrated.
- No integrated F11 physical hardware execution has occurred.
- Earlier isolated modular addition compilation is separate evidence.
- No production cryptographic vulnerability is established.
- NFT anchoring is not performed by this step.

This research does not demonstrate a successful quantum attack against a deployed blockchain, wallet, signature scheme or production elliptic curve.

## 12. Reproducibility and evidence integrity

The permanent software inventory and consolidated scientific evidence are protected by SHA-256 fingerprints.

The consolidated evidence distinguishes reported historical terminal results from directly executed permanent integration regression metrics.

Reproducing the research requires the corresponding QNOID source tree, its transitive dependencies and a compatible Python/Qiskit environment.

This report is a consolidated research record, not a complete standalone environment lockfile or raw experimental archive.

### 12.1 Primary evidence

- [Consolidated mathematical evidence](evidence/QS-HERON-052/consolidated_mathematical_evidence.json)
- [Consolidated SHA-256 manifest](evidence/QS-HERON-052/SHA256SUMS.txt)
- [Permanent integrated arithmetic](algorithms/integrated_arithmetic_11.py)
- [Permanent integration validation](evidence/QS-HERON-051/validation_summary.json)
- [Earlier prime-field research](MODULO_11_PRIME_FIELD_RESEARCH.md)

### 12.2 Protected evidence inventory

| File | SHA-256 |
|---|---|
| `algorithms/fourier_transform_7.py` | `034f3dfa6ec2e6e722397ae3d85f0d95a818faa52d15f3d1960f1103321bfd9e` |
| `algorithms/integrated_arithmetic_11.py` | `529554339a3c458a733700361a9134b491d9d17175d7360d352854088726835b` |
| `algorithms/register_preparation_7.py` | `0683d6e0a8968997e4a84a3c8488926a1be6e92f57c51eca2cc6ce089deb17fc` |
| `elliptic_curve/affine_coordinates_11.py` | `eee037a08f42b9a58e03d2ae4c34e6dfd9e311ab21058899d93cc3ab93582879` |
| `elliptic_curve/affine_curve_11.py` | `c3617b7a914330f7ee39f655f99a8bac8475e88c63a6e62621cae189c91b096e` |
| `elliptic_curve/controlled_translation_11.py` | `48672fe593acceef7de57fa596656ddd98915feb509986891bcce89cabd55a1d` |
| `elliptic_curve/optimised_affine_slope_11.py` | `80a97681ea3df1ee7b71f8ffac9f5b6cca757fa9f510b6be4e4a659b8a8efc70` |
| `elliptic_curve/point_addition_11.py` | `25637be9e8cc6bbfda6b2032a373774a260a4aa67390d56f9efd9ce8648be129` |
| `elliptic_curve/point_classification_11.py` | `4d0ddfa9050696f7da5638a5cd4c9e7a7987a7439ebbd8a0a892ef244a9ba23f` |
| `elliptic_curve/point_encoding_11.py` | `7a877c1454fdd77c0f169ca9066db0fb04fa98cb08b633c50c414ecadf709ae9` |
| `elliptic_curve/scalar_multiplication_11.py` | `de04f361a1bec24f42bd10efaf1efdf06d36f99f27e999dfa5ef05088bd7f368` |
| `elliptic_curve/slope_inputs_11.py` | `d2d7cda3a863947a5a1b691479aa5ed765601c5966f592513393375ba5231389` |
| `evidence/QS-HERON-051/SHA256SUMS.txt` | `233eac4250d3da7e1d93cf2fccdf81cee83518501ad2d96bff7eb1d1a1899702` |
| `evidence/QS-HERON-051/validation_summary.json` | `43bfcf2b43c481869b0f422b22797e1244a379655333ab569ce3cf25f21cf23d` |
| `evidence/QS-HERON-052/consolidated_mathematical_evidence.json` | `d3a4d97df2264c484c337b14ad7994ee9f16a6e9939c8b9afa86727b9ce49b06` |
| `prime_field/modular_addition_11.py` | `e20a78cba268647aebdba671a9b79338f4d3fdfb8f0cab44d5a46c17074e854b` |
| `prime_field/modular_doubling_11.py` | `2de6c312f4f7ab4258d57717657bb86119828004ee241d5c133500dea94f5672` |
| `prime_field/modular_squaring_11.py` | `5d50366bcc7a91065ca25b2566c2b21c85a29954bba94f0153e3e3eb185f85ed` |
| `prime_field/optimised_inversion_11.py` | `ea440569a7f04b44a7e4e7e73e808ce1177176fe682875b5febf9fc1bd1d5aa9` |
| `prime_field/optimised_multiplication_11.py` | `d9589ad2acb02e011e4a4000afa0c8f3a257487111eec6d5f892e947d697e681` |

## 13. Parano1d NFT evidence preservation

The intended evidence-preservation mechanism uses Parano1d NFTs to record fingerprints of verified research artifacts.

NFT-based anchoring can provide a tamper-evident reference to preserved research bytes. It does not independently establish scientific correctness or authenticate quantum hardware execution.

No NFT has been minted for this consolidated F11 research publication by this step.

## 14. Conclusions

The F11 educational arithmetic programme has completed all 17 planned mathematical milestones.

The permanent integrated implementation demonstrates coherent fixed-generator arithmetic with 80 logical qubits, seven equally weighted output components and successful workspace restoration.

The results establish a validated mathematical foundation for subsequent QSmartSelect integration, Heron-native compilation and controlled hardware research, without making unsupported claims about production cryptographic vulnerabilities.

The planned subsequent mathematical research will investigate an intermediate F13 architecture while preserving the existing F11 and F17 evidence.

---

**QNOID QuantumShield**

**Stay Parano1d. Verify Everything.**

