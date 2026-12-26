# QNOID — QuantumShield Research Report

## Reversible Elliptic Curve Mathematics and the Quantum Threat to Conventional Blockchain Cryptography

**Date:** 26 December 2026
**Research division:** QuantumShield
**Hardware optimisation division:** QSmartSelect
**Research programme:** Heron Mathematics
**Field modulus:** 17
**Elliptic curve group order:** 19
**Status:** Foundational mathematics validated — end-to-end quantum demonstration outstanding

---

## 1. Research objective

The objective of this research is to investigate the mathematical foundations through which quantum computing could eventually determine a conventional blockchain private key from its corresponding public key.

Many established blockchain networks rely on elliptic curve cryptography to secure digital signatures, wallet ownership and transaction authorisation.

The security of these systems depends substantially upon the computational difficulty of the Elliptic Curve Discrete Logarithm Problem (ECDLP).

QuantumShield investigates how reversible elliptic curve arithmetic, combined with quantum superposition, interference and Fourier processing, could provide a computational route towards solving this problem.

## 2. Research hypothesis

The QNOID research team believes that the reversible mathematical framework developed for the modulo-17 elliptic curve provides a foundational blueprint for investigating the eventual quantum determination of private keys from public keys on conventional blockchains that rely on elliptic curve cryptography.

Our research is consistent with the established theoretical implications of Shor's algorithm.

We believe that continued advancements in quantum hardware, quantum error correction, reversible arithmetic, circuit optimisation and logical qubit availability could eventually enable significantly larger implementations of these mathematical principles.

However, this remains a research hypothesis concerning practical scalability. Our current implementation does not demonstrate the recovery of production blockchain private keys.

## 3. Mathematical research environment

The research uses the elliptic curve:

**y² = x³ + 2x + 2 (mod 17)**

The selected curve has the following properties:

| Parameter | Value |
|---|---|
| Prime field | F17 |
| Curve coefficient a | 2 |
| Curve coefficient b | 2 |
| Generator point | (5,1) |
| Group order | 19 |
| Coordinate register width | 5 qubits |
| Scalar register width | 5 qubits |
| Canonical point register | 11 qubits |

This controlled mathematical environment allows QuantumShield to investigate the fundamental operations underlying elliptic curve cryptography without targeting real blockchain wallets or assets.

## 4. Mathematical achievements

The research programme has implemented and validated the following mathematical components:

- Reversible binary arithmetic.
- Prime-field modular addition and subtraction.
- Modular multiplication and optimised modular multiplication.
- Modular doubling.
- Modular squaring.
- Modular inversion and optimised modular inversion.
- Affine slope calculation.
- Affine coordinate calculation.
- Elliptic curve point classification.
- Exceptional point handling.
- Complete reversible elliptic curve point addition.
- Controlled reversible point translation.
- Reversible scalar multiplication.
- Exact order-19 quantum Fourier transformation.
- Inverse quantum Fourier transformation.
- Exact quantum group-register preparation.

These components establish a foundation for constructing a quantum algorithm investigating the Elliptic Curve Discrete Logarithm Problem.

The arithmetic implementation avoids precomputed scalar multiplication lookup tables and is constructed from reversible mathematical operations.

## 5. Mathematical validation

The following results were recorded during development.

| Mathematical operation | Validation results |
|---|---:|
| Modular addition | 289/289 PASS |
| Modular multiplication | 4,913/4,913 PASS |
| Optimised modular multiplication | 4,913/4,913 PASS |
| Modular squaring | 289/289 PASS |
| Modular inversion | 544/544 PASS |
| Optimised modular inversion | 289/289 PASS |
| Optimised affine slope | 4,913/4,913 PASS |
| Affine coordinate calculation | 83,521/83,521 PASS |
| Elliptic curve point classification | 361/361 PASS |
| Complete point addition | 361/361 PASS |
| Controlled point translation | 722/722 PASS |
| Scalar multiplication | 608/608 PASS |
| Scalar multiplication inverse | 608/608 PASS |
| Fourier basis roundtrip | 32/32 PASS |
| Fourier coherent superpositions | 32/32 PASS |
| Fourier mixed-subspace validation | 16/16 PASS |
| Dual quantum register preparation | 361/361 PASS |

No arithmetic failures were reported in the final successful validation runs.

The large reversible arithmetic circuits were validated through exact Boolean gate-permutation testing. The smaller Fourier and register-preparation components underwent numerical statevector validation.

These methods establish component-level mathematical correctness within the tested domains but do not replace an end-to-end quantum experiment.

## 6. Circuit optimisation achievements

QuantumShield and QSmartSelect investigated mathematical and hardware-aware optimisation techniques specifically relevant to IBM Heron quantum processors.

The research incorporated:

- Heavy-hex connectivity considerations.
- Native CZ entangling operations.
- Fractional RZZ and RX gates.
- Relative-phase logical operations.
- Compute-uncompute techniques.
- Calibration-aware physical qubit selection.
- Interaction-aware circuit layout.
- Qiskit optimisation level 3.

The optimised modular multiplication implementation achieved the following improvements.

| Metric | Original | Optimised |
|---|---:|---:|
| Logical gates | 2,032 | 811 |
| Logical depth | 2,032 | 779 |
| Logical qubits | 19 | 19 |

This represents approximately a 60.09% reduction in logical gate count and a 61.66% reduction in logical circuit depth.

Following compilation against the IBM Fez fractional-gate hardware target and interaction-aware layout optimisation, the following results were obtained.

| Metric | Baseline | Optimised |
|---|---:|---:|
| Entangling gates | 42,784 | 17,174 |
| Total compiled gates | 158,944 | 64,288 |
| Compiled depth | 74,343 | 30,415 |

These results demonstrate an approximately 59.86% reduction in compiled entangling gates and a 59.09% reduction in compiled circuit depth.

These are compilation benchmarks, not physical execution results. Routing outside the initially recommended physical region remained necessary.

## 7. Computational resource requirements

Despite substantial mathematical optimisation, the resource requirements of complete reversible elliptic curve arithmetic remain considerable.

| Mathematical component | Logical qubits | Logical gates | Logical depth |
|---|---:|---:|---:|
| Optimised multiplication | 19 | 811 | 779 |
| Modular squaring | 19 | 821 | 781 |
| Optimised inversion | 39 | 7,359 | 6,958 |
| Optimised affine slope | 49 | 15,529 | 14,686 |
| Affine coordinates | 44 | 2,277 | 2,070 |
| Point classification | 38 | 76 | 15 |
| Slope inputs | 63 | 3,718 | 3,245 |
| Complete point addition | 98 | 43,244 | 40,016 |
| Controlled translation | 99 | 86,511 | 80,039 |
| Scalar multiplication | 103 | 432,569 | 400,187 |

These figures represent logical circuit resources before complete native hardware decomposition.

The full quantum discrete logarithm algorithm would introduce additional mathematical operations and resource requirements.

## 8. Current quantum hardware limitations

The QNOID research team considers the complete modulo-17 implementation unsuitable for a meaningful physical demonstration on the currently available IBM quantum hardware.

The principal limitations include:

- Excessive circuit depth.
- Accumulation of quantum gate errors.
- Quantum decoherence.
- Physical connectivity and routing overhead.
- Additional native gate decomposition.
- Insufficient fault-tolerant logical quantum resources for this implementation.

Although the nominal physical qubit count of IBM Fez exceeds the logical width of our scalar multiplication circuit, physical qubit availability alone does not establish computational feasibility.

The distinction between physical and fault-tolerant logical qubits is fundamental.

No complete modulo-17 private-key recovery experiment has been submitted to IBM quantum hardware.

Consequently, QuantumShield cannot currently provide experimental proof that this implementation can recover even the controlled modulo-17 private key through physical quantum execution.

## 9. Implications for conventional blockchain security

Conventional blockchain systems using elliptic curve digital signatures face a recognised theoretical threat from sufficiently capable quantum computers.

Examples include:

- Bitcoin's secp256k1-based signature systems.
- Ethereum's secp256k1-based externally owned account signatures.
- Solana's Ed25519-based transaction signatures.

Although these systems use different cryptographic constructions and parameters, their conventional elliptic curve signature security depends upon mathematical problems that sufficiently capable quantum algorithms could undermine.

The QNOID research does not establish that these blockchains are currently vulnerable to practical quantum private-key recovery.

Instead, it provides a controlled mathematical research framework for investigating the underlying threat.

Scaling from our small educational curve to production cryptographic parameters would require substantial additional research and engineering advances.

## 10. Evidence preservation

The mathematical source files have been preserved incrementally within the private QNOID GitHub repository.

Source integrity has been checked using SHA-256 fingerprints, with successful remote commit verification.

**Latest mathematical preservation checkpoint:**

Commit SHA:
`1c6001f30e60553a92e28487e9c74d30520c6c01`

Checkpoint: QS-HERON-030

Resource assessment: QS-HERON-031

Repository visibility: Private

Remote commit verification: MATCH

The preserved source files provide a reproducible foundation for future research, independent examination and further mathematical development.

## 11. Future research direction

The next stage of QuantumShield research will investigate smaller elliptic curves with reduced computational resource requirements.

The objective is to determine whether a controlled, small-scale quantum discrete logarithm experiment can be executed on IBM Heron hardware with meaningful results.

Any successful physical demonstration will be evaluated against independently calculated mathematical references, with raw measurements, circuit configurations and verification evidence preserved.

The modulo-17 research will remain available as a more extensive mathematical blueprint for future development.

## 12. Research conclusion

The QNOID research team believes that the reversible elliptic curve mathematics developed through QuantumShield represents a meaningful foundational blueprint for investigating the eventual quantum determination of conventional blockchain private keys from their corresponding public keys.

Our research has demonstrated component-level mathematical correctness across extensive validation tests and substantial reductions in circuit complexity through mathematical and hardware-aware optimisation.

However, the computational requirements of our current modulo-17 implementation exceed what we consider practically executable with meaningful fidelity on the available IBM quantum hardware.

We therefore distinguish between three separate conclusions:

**Mathematical foundation:** Implemented and validated at component level.

**Theoretical quantum threat:** Consistent with established quantum computing research and Shor's algorithm.

**Practical quantum private-key recovery:** Not demonstrated.

The absence of a successful physical demonstration does not invalidate the mathematical foundations established through this research. Equally, mathematical correctness alone does not establish practical scalability or prove that production blockchain cryptography can currently be compromised.

QuantumShield will continue investigating this distinction through controlled mathematical development, hardware-aware optimisation and verifiable quantum experimentation.

**QNOID — Researching tomorrow's cryptographic challenges through today's quantum technology.**
