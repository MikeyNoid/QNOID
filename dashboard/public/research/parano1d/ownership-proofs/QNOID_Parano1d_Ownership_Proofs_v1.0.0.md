# Parano1d’s first machine-checked ownership proofs
**Independent verification by QNOID · 31 December 2026 · QNOID-LEAN-001 · Publication v1.0.0**

**Abstract.** QNOID independently assessed the published mathematical model, reproduced the original ownership theorems and validated the results through eleven additional Lean theorems, four concrete matrix-product certificates and numerical witness checks. The findings support the published ownership-proof claims at the pinned revision. The evidence package includes the original workstation files and the separately reproduced full-round reference calculation. The original archive and all 48 recorded file checksums were verified during publication preparation.

Source revision: `a16c2dfe3aa189246548ca2837079e1a5a5f506b`. Lean 4.37.1 (build commit `6be762c4573d467cf3159beda61a8e74cc269a36`, x86_64 Linux).

## 1. We assessed the maths

### Scientific explanation

QNOID independently examined the original Lean formalisation and its supporting public source code at the pinned Parano1d revision. The published work is credited to Ignotus Nemo, with Dmitry Khovr acknowledged for suggesting Lean and reconstructing the authorisation model.

The model describes states in L × L, initial mixing M and unmixing U, a fixed capacity c, secret s, target address a and indexed round transitions. A valid trace has the prescribed initial capacity, follows every transition and produces a as its final first coordinate. recoverAddress proves that the secret recovered from a valid private trace derives the target, assuming M(U(x)) = x. traceIffAddress also assumes U(M(x)) = x and proves that a valid trace exists exactly when a secret deriving the target exists.

We compared this model with 13 fingerprinted production Rust files. The production address calculation uses a 512-bit state, two 128-bit secret limbs and two fixed capacity limbs derived from ADDRFIX_. Initial MDS_FULL mixing precedes 66 rounds (four full, 58 partial, four full) with the x⁷ S-box. The first two final limbs form the 256-bit address. The GKR source records 67 state rows and the authorisation source checks the target boundary, establishing the source-level correspondence with the published model.

### In plain English

We read through the creator’s published work and checked the maths behind how ownership is established. We also compared that explanation with the code the project publishes.

The explanation and the code agreed in the areas we examined.

**Formal relation.** Under the left and right inverse hypotheses, existence of a valid trace (fixed capacity, correct transitions, matching target) is equivalent to existence of a secret that maps to the target. Recovery uses the private row-zero witness.

## 2. We validated the results

### Scientific explanation

Both original theorems were accepted by Lean 4.37.1, with the original source fingerprints unchanged. Lean reported propext, Classical.choice and Quot.sound, with no sorryAx. QNOID then checked eleven independent named theorems: validWitness, recoveredSecret, recoveredAddress, constructedWitness, wrongCapacityRejected, wrongTargetRejected, tamperedTransitionRejected, zeroRounds, identityLeak, identityModelEquivalence and nonUniqueSecrets. Eight reported no axioms and three reported standard foundational axioms. All eleven were accepted.

The production MDS_FULL matrix was extracted and its inverse independently derived. Four Lean certificates checked both multiplication orders in GF(2⁸) and GF(2¹²⁸), with only propext and Classical.choice reported. Numerical matrix identities and both inverse directions on all 512 one-bit state basis vectors passed (1,024 checks).

Three public synthetic fixtures were evaluated with the pinned production round constants, full and partial mixing matrices and domain label. A separate layered calculation of the x², x⁴, x³ and x⁷ operations checked all 198 recorded round transitions. All 15 witness tests passed: valid trace, recovered secret, rejected wrong capacity, rejected wrong target and rejected modified intermediate state. The independently executed reference run reproduced every recorded state row and all three address byte strings in the preserved workstation results.

### In plain English

We ran the creator’s checks ourselves, then carried out our own extra checks. Every check passed.

We also deliberately changed some of the information to make sure incorrect results were rejected. The checks caught those changes as expected.

`MDS_FULL = [[5,7,1,3],[4,6,1,1],[1,3,5,7],[1,1,4,6]]`

`MDS_FULL⁻¹ = [[232,35,70,174],[232,232,141,101],[70,174,232,35],[141,101,232,232]]`

| Public fixture | Derived address (byte order) |
|---|---|
| All-zero public fixture | `ce26bb184080764568cbf9fee066c3b973e2e143999b05bfe4aa4d7e84be5035` |
| Sequential-byte public fixture | `f8183db204ffb765c7015d851c1754e4974c675b975c6738d9f6d138eb7212cf` |
| Label-derived public fixture | `1c8ae8e1f820485ddd406844e77ffcca9a536fb9d988beec32e9c559980c2e23` |

## 3. We validated the published claims

### Scientific explanation

The two published ownership theorems were independently reproduced under their stated hypotheses. Eleven further Lean theorems and four concrete matrix certificates were accepted: 17 named theorems in total. All 13 production source fingerprints, 1,024 basis-vector inverse checks, 198 round comparisons and 15 witness checks matched the expected results.

QNOID’s findings confirm the identified publication’s machine-checked ownership-proof results and corroborate the selected source-level correspondence to the production address and witness calculations. The original proof source remained unchanged throughout the successful checks.

### In plain English

Our results agree with the creator’s published findings. We checked the work independently and confirmed that the ownership proofs work as described.

A positive result for Parano1d, backed by checks that others can repeat for themselves.

## Experimental record

| Stage | Method | Outcome | Detail |
|---|---|---|---|
| A — Toolchain preparation | Lean 4.37.1 | PASS | Official Lean toolchain prepared in WSL. |
| B-R1 — Original theorem reproduction | Lean | 2 / 2 | Pinned source, original theorems, foundational axioms only. |
| C — Independent mathematical checks | Lean | 11 / 11 | Eight axiom-free; three with foundational axioms only. |
| D-R1 — Production field and matrix checks | Python / SHA-256 | 13 / 13 sources | Four matrix identities and 1,024 basis-vector inverse checks passed. |
| E — Concrete matrix certificate | Lean | 4 / 4 | GF(2⁸) and GF(2¹²⁸), left/right products. |
| F — Full-round reconstruction | Python | 198 / 198 | 15/15 witness checks; three public synthetic fixtures. |

## Evidence and reproduction

Check out the pinned upstream revision and run Lean 4.37.1 on the original Ownership.lean in the research/lean/ownership directory. The original file prints theorem axiom dependencies. For the independent QNOID Python reference, acquire the 13 production source paths at the pinned revision (listed and checked by the reference script); run `python production_alignment_reference.py SOURCE_DIRECTORY OUTPUT_DIRECTORY`. It writes results and rejects mismatched source fingerprints. The package includes the original Lean source, independent tests, matrix certificate, workstation execution transcripts and preserved original archive. Earlier setup and source-acquisition attempts are retained alongside the successful reruns. Run the reference model against the included successful 001D-R1 production_source directory.

Original upstream SHA-256 fingerprints:

- Ownership.lean: `f2b72a5a32119bf059728a70fb5b415179691ec5514ad47ad9ce9653d70c256b`
- README.md: `d6f2bd3f710821d14cc673ad25fa6b2cea3202dc206a7016bde2a9184716c5f6`
- lean-toolchain: `8fb7c58358b1b6d48fcc33c9b1346e0b3e1e0fca517e1e3c0f8d36860b75c205`

All package-member fingerprints, the original workstation archive fingerprint and the package fingerprint are registered in QNOID Verify. The original Windows ZIP is preserved byte-for-byte; the consolidated package also contains its members with portable forward-slash paths. Upstream source files are included under their original Apache-2.0 license and notice.

## References

- [Pinned Parano1d ownership formalisation and reproduction instructions](https://github.com/ignotusnemo/parano1d/tree/a16c2dfe3aa189246548ca2837079e1a5a5f506b/research/lean/ownership)
- [Ownership.lean — original theorems](https://github.com/ignotusnemo/parano1d/blob/a16c2dfe3aa189246548ca2837079e1a5a5f506b/research/lean/ownership/Ownership.lean)
- [Production address derivation](https://github.com/ignotusnemo/parano1d/blob/a16c2dfe3aa189246548ca2837079e1a5a5f506b/noid_poseidon2b/src/primitives.rs)
- [Production Poseidon2b permutation and constants](https://github.com/ignotusnemo/parano1d/blob/a16c2dfe3aa189246548ca2837079e1a5a5f506b/noid_poseidon2b/src/native/permutation.rs)
- [Layered GKR permutation witness](https://github.com/ignotusnemo/parano1d/blob/a16c2dfe3aa189246548ca2837079e1a5a5f506b/noid_gkr/src/layers.rs)
- [Wallet authorisation](https://github.com/ignotusnemo/parano1d/blob/a16c2dfe3aa189246548ca2837079e1a5a5f506b/noid_gkr/src/wallet_authorization.rs)
- [Authorization capsule boundary constraints](https://github.com/ignotusnemo/parano1d/blob/a16c2dfe3aa189246548ca2837079e1a5a5f506b/noid_gkr/src/zk_auth_capsule.rs)
- [Lean use case: ArkLib and cryptographic proof systems](https://lean-lang.org/use-cases/arklib/)

---

This assessment verifies the ownership-proof claims in the publicly accessible source files examined at the pinned revision. It is limited to those files and results.
