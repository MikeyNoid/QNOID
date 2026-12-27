# QuantumShield: F11 Prime-Field Arithmetic Research

**Project:** QNOID

**Research programme:** QuantumShield / Heron-native mathematics

**Research stages:** QS-HERON-034 to QS-HERON-040

**Milestone date:** 27 December 2026

**Status:** Core prime-field arithmetic implementation complete.

> Stay Parano1d. Verify Everything.

## 1. Research objective

Develop and validate reusable reversible arithmetic over the
prime field F11, extending the existing F17 research architecture
without replacing or modifying the historical F17 implementations.

The arithmetic is intended to support subsequent controlled
elliptic curve quantum computing experiments.

Mathematical development is not conditional upon successful
physical quantum hardware execution.

## 2. Mathematical configuration

- Prime field modulus: 11.
- Coordinate register width: four qubits.
- Valid field elements: integers zero through ten.
- Clean arithmetic workspace required.
- Modular inversion uses zero contribution for input zero.
- No precomputed circuit lookup tables.

The selected educational elliptic curve is:

    y^2 = x^3 + 2x + 7 (mod 11)

The curve has prime group order seven and generator G = (6, 2).

The curve configuration is distinct from the field modulus.
The prime-field milestone does not constitute completion of
the reversible elliptic curve implementation.

## 3. Permanent software

| Operation | Software |
|---|---|
| Addition | prime_field/modular_addition_11.py |
| Doubling | prime_field/modular_doubling_11.py |
| Multiplication | prime_field/optimised_multiplication_11.py |
| Squaring | prime_field/modular_squaring_11.py |
| Inversion | prime_field/optimised_inversion_11.py |

## 4. Logical resource measurements

| Operation | F17 qubits | F11 qubits | F17 depth | F11 depth | F17 gates | F11 gates |
|---|---:|---:|---:|---:|---:|---:|
| Addition | 14 | 12 | 106 | 90 | 127 | 115 |
| Doubling | 7 | 6 | 21 | 16 | 22 | 18 |
| Multiplication | 19 | 16 | 779 | 535 | 811 | 568 |
| Squaring | 19 | 16 | 781 | 537 | 821 | 576 |
| Inversion | 39 | 28 | 6958 | 3723 | 7359 | 4024 |

### Percentage reductions

| Operation | Qubits | Depth | Gates |
|---|---:|---:|---:|
| Addition | 14.2857% | 15.0943% | 9.4488% |
| Doubling | 14.2857% | 23.8095% | 18.1818% |
| Multiplication | 15.7895% | 31.3222% | 29.9630% |
| Squaring | 15.7895% | 31.2420% | 29.8417% |
| Inversion | 28.2051% | 46.4932% | 45.3187% |

These comparisons describe logical circuit resources across
different field sizes. They are not claims of equivalent-size
algorithmic speedup or physical quantum hardware performance.

## 5. Scientific validation

### Modular addition

- Exhaustive valid-domain basis validation: 121/121 PASS.
- Coherent superposition validation: 17/17 PASS.
- Inverse coherent validation: 17/17 PASS.
- Permanent imported module regression: PASS.

### Modular doubling

- Exhaustive valid-domain basis validation: 11/11 PASS.
- Coherent superposition validation: 17/17 PASS.
- Inverse coherent validation: 17/17 PASS.
- Permanent imported module regression: PASS.

### Optimised modular multiplication

- Exhaustive forward Boolean validation: 1331/1331 PASS.
- Exhaustive inverse Boolean validation: 1331/1331 PASS.
- Total Boolean gate evaluations: 1,512,016.
- Dense coherent validation: 17/17 PASS.
- Dense inverse validation: 17/17 PASS.
- Permanent imported module regression: PASS.

### Modular squaring

- Exhaustive forward Boolean validation: 121/121 PASS.
- Exhaustive inverse Boolean validation: 121/121 PASS.
- Total Boolean gate evaluations: 139,392.
- Dense coherent validation: 5/5 PASS.
- Dense inverse validation: 5/5 PASS.
- Permanent imported module regression: PASS.

### Optimised modular inversion

Fermat exponentiation uses the addition chain:

    1 -> 2 -> 4 -> 8 -> 9

Three forward squarings compute intermediate powers.
One multiplication accumulates the ninth power.
Three inverse squarings restore intermediate registers.

- Fermat identity validation: 11/11 PASS.
- Exhaustive forward Boolean validation: 121/121 PASS.
- Exhaustive inverse Boolean validation: 121/121 PASS.
- Total Boolean gate evaluations: 973,808.
- Sparse coherent validation: 5/5 PASS.
- Sparse inverse validation: 5/5 PASS.
- Permanent imported module sparse regression: PASS.
- Permanent regression amplitude error: zero.
- Permanent regression workspace leakage: zero.
- Permanent regression inverse roundtrip error: zero.

Zero-error sparse results describe exact amplitude transport
under the classified permutation-gate interpretation.

They are not measurements of physical quantum hardware fidelity.

## 6. Sparse simulation methodology

The arithmetic circuits use exact reversible Boolean gates.
Their computational-basis action permits sparse transport of
complex amplitudes without dense statevector allocation.

The sparse evaluator was cross-validated against Qiskit
Statevector using four permanent arithmetic modules.

- Forward cross-validation: 4/4 PASS.
- Inverse cross-validation: 4/4 PASS.
- Total occupied input components: 1584.
- Maximum forward amplitude difference: 2.3892884932170175e-14.
- Maximum inverse amplitude difference: 4.8380377244475864e-14.
- Maximum sparse roundtrip error: zero.

The complete 28-qubit inversion circuit was not independently
simulated using a dense statevector.

Sparse and Boolean validation share the same gate interpretation.
Additional methods are required for gates introducing phases
or general superposition transformations.

## 7. Preliminary Heron-native compilation evidence

The F11 and F17 modular addition circuits were compiled against
the IBM ibm_fez fractional-gate target using optimisation level
three and three transpiler seeds: 11, 17 and 42.

| Median metric | F17 | F11 |
|---|---:|---:|
| Native circuit depth | 1890 | 1769 |
| Total native gates | 3554 | 3281 |
| Native entangling gates | 878 | 776 |

Median native entangling-gate reduction: approximately 11.62%.

These results apply only to the modular addition comparison.
The evidence preserves reported compilation summaries, not
complete raw compiled circuits or calibration snapshots.

Compiled mathematical equivalence was not independently
established by this comparison.

No physical hardware jobs were submitted.

## 8. Evidence inventory

- [Compilation comparison](evidence/QS-HERON-035C/compilation_comparison.json)
- [Multiplication validation](evidence/QS-HERON-038/validation_summary.json)
- [Squaring validation](evidence/QS-HERON-039/validation_summary.json)
- [Inversion and simulator validation](evidence/QS-HERON-040/validation_summary.json)

Evidence records distinguish reported prototype terminal
summaries from directly measured permanent-module regressions.

Addition and doubling validation figures in this report are
transcribed from the reported development terminal summaries.
Separate raw validation archives for these stages are not
included in this publication.

## 9. Limitations

- Validation is restricted to valid field elements and clean workspace.
- No claim of globally minimum circuit resources.
- No claim of practical cryptographic key recovery.
- No production blockchain cryptography has been attacked.
- No physical quantum hardware execution at this milestone.
- No physical hardware fidelity measurement.
- No NFT evidence anchor created for this milestone yet.
- The F11 elliptic curve and quantum algorithm implementations
  remain subsequent research objectives.

## 10. Next research objectives

1. Reversible elliptic curve point encoding and classification.
2. Modular slope calculations.
3. Point addition and doubling.
4. Controlled point translation and scalar multiplication.
5. Quantum register preparation and Fourier mathematics.
6. Complete mathematical validation.
7. QSmartSelect integration and Heron-native compilation.
8. Controlled hardware execution if practical and approved.
9. Scientific publication and Parano1d NFT evidence verification.
10. Extension to F13.

## 11. SHA-256 software and evidence inventory

| File | SHA-256 |
|---|---|
| `evidence/QS-HERON-035C/compilation_comparison.json` | `e9be46b3b1153592ae56788e0aa5c716f44a720d5c0aaeb598f699fbb1d3a0e7` |
| `evidence/QS-HERON-035C/compilation_comparison.json.sha256` | `a5134f9785c8a17dd0e3cdc208478a929512834d78f2a0138af98727ce9b1c4e` |
| `evidence/QS-HERON-038/SHA256SUMS.txt` | `3cee69908d38963a02bf154f5c3af012cf2af401f0e02d8bcd2392a37d662e64` |
| `evidence/QS-HERON-038/validation_summary.json` | `f921b4c027e3d6f09ca6fa16700b3bb27d526639b94f0fa7e1236d9d9c711d5f` |
| `evidence/QS-HERON-039/SHA256SUMS.txt` | `faa6976ac0e1bfd42b09b6d704c0fb1e2116cb30984277799e0adaa55fa1f48e` |
| `evidence/QS-HERON-039/validation_summary.json` | `3e94f2fabc78c2b1e76bb4964ae487680aba0893f7bc6c78783a8308c3480f1a` |
| `evidence/QS-HERON-040/SHA256SUMS.txt` | `9b76c7cccf37cfba387e803cd8159991e184b62af40d420a91a05f83f5b0dccf` |
| `evidence/QS-HERON-040/validation_summary.json` | `d8e0faf51f92e28391d7ab26c28fe506cddc2afb9bb984770ef5ae7cbcc4bd14` |
| `prime_field/modular_addition_11.py` | `e20a78cba268647aebdba671a9b79338f4d3fdfb8f0cab44d5a46c17074e854b` |
| `prime_field/modular_doubling_11.py` | `2de6c312f4f7ab4258d57717657bb86119828004ee241d5c133500dea94f5672` |
| `prime_field/modular_squaring_11.py` | `5d50366bcc7a91065ca25b2566c2b21c85a29954bba94f0153e3e3eb185f85ed` |
| `prime_field/optimised_inversion_11.py` | `ea440569a7f04b44a7e4e7e73e808ce1177176fe682875b5febf9fc1bd1d5aa9` |
| `prime_field/optimised_multiplication_11.py` | `d9589ad2acb02e011e4a4000afa0c8f3a257487111eec6d5f892e947d697e681` |

---

QNOID QuantumShield Research

Stay Parano1d. Verify Everything.
