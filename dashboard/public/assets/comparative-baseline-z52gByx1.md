# QNOID QuantumShield
## Comparative Blockchain Quantum Security Baseline

Version: 0.1
Date: 25 December 2026
Status: Initial research

## 1. Research objective

Investigate the security implications of quantum computing for conventional blockchain networks and compare their cryptographic architectures with Parano1d.

The objective is to identify potential vulnerabilities, investigate existing defences and determine whether Parano1d offers measurable advantages under equivalent quantum threat models.

## 2. Ethereum

### Cryptographic architecture

- ECDSA over secp256k1 for externally owned account signatures.
- BLS signatures for validator consensus.
- KZG polynomial commitments for data availability.

### Quantum threat assessment

Shor's algorithm could threaten the elliptic-curve assumptions underlying ECDSA and BLS.

KZG commitments also rely on cryptographic assumptions requiring post-quantum consideration.

Grover's algorithm provides a quadratic speed-up for generic search, affecting the security margins of hash-based constructions.

### Existing mitigation work

Ethereum is researching post-quantum replacements across account signatures, consensus signatures and data availability.

The published quantum roadmap targets H1 2027. This is a target, not a completed migration.

## 3. Solana

### Cryptographic architecture

- Ed25519 transaction signatures.
- Ed25519 transaction fee-payer authentication.
- Additional cryptographic mechanisms supporting consensus and applications.

### Quantum threat assessment

Shor's algorithm could threaten the elliptic-curve assumptions underlying Ed25519.

### Existing mitigation work

Solana's December 2026 documentation describes SIMD-0759 and a v2 transaction format supporting ML-DSA-44.

Current documented position:
- ML-DSA-44 is the first additional post-quantum signature scheme.
- v2 transaction testing is available on edgenet.
- Expected mainnet activation is February 2027.
- Existing Ed25519 accounts are not automatically migrated.
- Validator consensus protection is a separate research and development area.

These are development plans and test-cluster capabilities, not completed network-wide migration.

## 4. Parano1d

### Published cryptographic architecture

- 256-bit wallet master secret.
- Poseidon2b address derivation.
- Signatureless wallet spending authorisation.
- Zero-knowledge proof of ownership.
- Binary-field arithmetic including GF(2^128).
- Ed25519 peer identity through libp2p.
- Poseidon2b-based proof-of-work digest.

### Quantum threat assessment

The absence of conventional elliptic-curve signatures in ordinary wallet spending removes one important attack surface.

However, the following require independent investigation:

1. Quantum preimage resistance of Poseidon2b.
2. Security of wallet-secret derivation.
3. Quantum soundness of the zero-knowledge proof system.
4. Security margins of binary-field constructions.
5. Ed25519 peer identity exposure.
6. Quantum implications for proof of work.

The architecture's post-quantum claims must be independently assessed rather than assumed.

## 5. Comparative research questions

| Area | Ethereum | Solana | Parano1d |
|---|---|---|---|
| Wallet signatures | ECDSA | Ed25519 | Signatureless ZK |
| Hash security | Multiple constructions | Multiple constructions | Poseidon2b |
| Proof security | Protocol-dependent | Protocol-dependent | ZK proof system |
| Peer identity | Protocol-dependent | Protocol-dependent | Ed25519 |
| Post-quantum migration | Under development | ML-DSA-44 development | Existing PQ-oriented architecture |

## 6. QuantumShield research programme

QS-001: Shor's algorithm and conventional blockchain signature security.

QS-002: Grover's algorithm and comparative hash security.

QS-003: Independent Parano1d security assessment.

QS-004: Practical post-quantum cryptographic demonstrations using ML-DSA and SLH-DSA.

## 7. Experimental methodology

Research will combine:

- Classical cryptographic analysis.
- Reduced-size quantum circuit demonstrations.
- Quantum circuit simulation.
- IBM Quantum hardware experiments where appropriate.
- Resource estimation.
- Reproducible statistical analysis.

Production-sized cryptographic systems will not be represented as broken based on reduced experimental demonstrations.

All experimental claims will distinguish theoretical analysis, simulation and actual hardware measurements.

## 8. Initial hypotheses

H1: Conventional elliptic-curve signatures are vulnerable in principle to sufficiently capable quantum computers.

H2: Parano1d's signatureless spending architecture removes the conventional elliptic-curve wallet-signature attack surface.

H3: Hash and zero-knowledge proof systems require separate quantum-security assessment.

H4: Post-quantum signature standards provide practical alternatives for suitable blockchain applications.

All hypotheses remain open to experimental testing.

## 9. Primary technical references

Ethereum:
https://pq.ethereum.org/faq/

Ethereum quantum roadmap:
https://ethereum.org/roadmap/security/quantum-resistance/

Solana post-quantum signing:
https://solana.com/upgrades/post-quantum-transaction-signing

Solana SIMD-0759:
https://github.com/solana-foundation/solana-improvement-documents/blob/main/proposals/0759-typed-transaction-signers.md

Parano1d signatureless ownership:
https://docs.parano1d.org/concepts/signatureless-ownership

Parano1d architecture:
https://docs.parano1d.org/architecture/overview

Parano1d networking:
https://docs.parano1d.org/architecture/networking

Parano1d proof of work:
https://docs.parano1d.org/protocol/proof-of-work

NIST ML-DSA:
https://csrc.nist.gov/pubs/fips/204/final

NIST SLH-DSA:
https://csrc.nist.gov/pubs/fips/205/final

## 10. Initial conclusion

Ethereum and Solana rely on conventional elliptic-curve transaction-signing systems, while both have post-quantum migration work underway.

Parano1d uses signatureless wallet authorisation and a proof-native architecture.

These differences justify comparative experimental research, but do not establish overall quantum superiority.

QuantumShield will investigate the relevant cryptographic assumptions through controlled experiments and reproducible evidence.

---

QNOID QuantumShield
Comparative Blockchain Security Research
