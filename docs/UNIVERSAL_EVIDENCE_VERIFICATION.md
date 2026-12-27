# QNOID Universal Evidence Verification

**Development checkpoint: 27 December 2026**

**Stay Parano1d. Verify Everything.**

## Purpose

The QNOID dashboard brings together scientific publications, research
evidence packages, software references and Parano1d Scientific Evidence NFTs.

The public verifier allows visitors to check whether a published
research package matches its recorded SHA-256 fingerprints before
downloading the verified bytes.

## Public evidence coverage

| Research publication | Package files | Original NFT-committed files | Method |
| --- | ---: | ---: | --- |
| Calibration-Aware Quantum Hardware Selection | 25 | 19 (NFT001) | Physical IBM Quantum hardware |
| Reversible Elliptic Curve Arithmetic | 40 | 34 (NFT002) | Mathematical validation and ideal simulation |
| Comparative Blockchain Quantum Security | 6 | 0 | Theoretical research |
| Total | 71 | 53 | Mixed research methods |

Experiment 012 R1-R5 contains 225,000 recorded quantum measurements,
225 circuits and five replications.

QuantumShield F11 contains 17 validated mathematical milestones.
It does not demonstrate physical F11 quantum execution or practical
elliptic curve private-key recovery.

## Using the online verifier

1. Open a research publication or Scientific Evidence NFT.
2. Copy the complete research package fingerprint or NFT evidence
   commitment fingerprint.
3. Open Verification on the QNOID dashboard.
4. Paste the fingerprint and select Verify Evidence.
5. Download the verified package if all required checks pass.

The public verdict is binary: VERIFIED or NOT VERIFIED.

Missing, modified, unexpected, unreadable or otherwise unverified
required evidence cannot receive verification approval.
Detailed technical results distinguish the reasons for failure.

## Verification architecture

The browser retrieves the selected registered package and calculates
SHA-256 fingerprints using Web Crypto. It compares the archive and
each required member against the embedded trusted evidence catalogue.

Archive members are inspected without extracting files onto the
visitor's computer. Inspection limits and ZIP structure checks
protect against malformed or unsafe archives.

The verified download uses the same checked bytes.

The catalogue registers the complete package fingerprint, every
expected member and the original NFT evidence commitment fingerprint
where one exists. Supplementary research records are separately
identified and are not represented as originally NFT-committed.

- [Verification engine](../dashboard/src/verification/verificationEngine.ts)
- [Trusted package catalogue](../dashboard/src/research/components/evidence-packages.json)
- [Public verification interface](../dashboard/src/verification/EvidenceVerifier.tsx)

## Complete evidence packages

| Package | SHA-256 |
| --- | --- |
| [Experiment 012 R1-R5](../dashboard/public/evidence/packages/QNOID_Experiment012_R1-R5_Evidence_v1.0.0.zip) | `1a4a84e44d6a7e5a476d18523678e4e56c8e4eebfd76c0b66a1034fdba620a74` |
| [QuantumShield F11](../dashboard/public/evidence/packages/QNOID_QuantumShield_F11_Evidence_v1.0.0.zip) | `9b16923a72d62de1f854db19c01bd28554e091cff3f58f9c2fb142c87e87df5f` |
| [QuantumShield comparative baseline](../dashboard/public/evidence/packages/QNOID_QuantumShield_Baseline_Evidence_v1.0.0.zip) | `ad07be4697a1112d42759392ca95c7ff6bb7213c8eea9431ac6c5a0d08f09edf` |

Each archive has an accompanying SHA-256 sidecar and internal
package manifests.

The original NFT commitments, artwork and research evidence are
preserved byte-for-byte.

## Why evidence integrity matters

Hypothetical examples include changing experimental results,
rewriting a scientific conclusion, removing an unfavourable
experiment, altering source code, replacing NFT artwork or adding
fabricated evidence.

A fingerprint mismatch establishes that bytes differ from the
reference. It cannot establish whether the difference was deliberate,
accidental or caused by repackaging.

## Scientific Evidence NFTs

The Scientific Evidence Series contains:

- NFT001: Experiment 012 R1-R5; block 431488.
- NFT002: QuantumShield F11; block 433150.

Their original commitments register 19 and 34 evidence files,
respectively.

An NFT evidence commitment fingerprint is not necessarily the
same as a wallet metadata hash or blockchain transaction identifier.

The online verifier checks registered evidence fingerprints.
It does not independently authenticate the blockchain transaction
or reconstruct and authenticate the original NFT metadata preimage.

## Trust model and limitations

A matching SHA-256 fingerprint demonstrates consistency with the
trusted reference, not scientific correctness, independently
authenticated hardware origin or independently verified blockchain
provenance.

The online verification engine and trusted catalogue are delivered
by the website. A compromised website could replace both.
Independent verification requires independently trusted reference
fingerprints.

No IBM hardware jobs or blockchain transactions are submitted by
the verification interface.

## Approved dashboard presentation standard

Future publications and Scientific Evidence NFTs should use:

- Dynamic publication counts and a shared Software Library.
- Complete evidence ZIP packages and fingerprint sidecars.
- Explicit physical hardware, simulation or theoretical classifications.
- Prominent complete-package fingerprints.
- Separately labelled NFT commitment fingerprints where applicable.
- Shared copyable fingerprint controls with copy confirmation.
- One fingerprint input and one prominent verification action.
- Binary public verification verdicts.
- Expandable detailed results rather than advanced public controls.
- Hypothetical tampering examples and clear scientific limitations.
- Consistent responsive QNOID styling and Back to Top navigation.

## Development validation and status

The verification engine recorded 10/10 passing automated acceptance
tests, including the three genuine archives, modified, missing and
unexpected evidence, unsafe and malformed ZIP rejection, byte-range
handling and unavailable evidence classification.

All 71 registered package members were checked in the engine tests.
All 53 original NFT-committed files were preserved.

The final local dashboard production build passed and the final
visual design was approved. One-click Experiment 012 verification
was demonstrated in the browser.

Full live deployment acceptance remains a separate checkpoint.

## Next development milestone

The standalone Universal Evidence Verification Software v1.0.0
is planned, not yet released. It will provide downloadable local
ZIP and individual file verification.

Historical verification software and research paths remain
preserved. This development milestone does not replace the
original eight-phase roadmap.

Pre-hackathon development is disclosed.
