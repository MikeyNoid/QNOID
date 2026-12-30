# QNOID checkpoint — NFT 004 and windowed arithmetic research
Date: 30 December 2026 (UK)
Frozen published revision: `209ea79bbf7b058afb3d941bb9f82adbde4a0196`.
Dashboard deployment and appearance confirmed by project owner. This checkpoint is additive; no anchored evidence or existing software is changed.

## Preserved milestone QS-HERON-053A–053F
- QuantumShield defines a validated F11 workload; QSmartSelect selects/compiles the hardware implementation; QuantumShield validates the handover and manages approved execution.
- Offline synthetic integration: 11/11 checks, zero hardware jobs. Live optimisation selected one of six eligible layouts, 272 native entanglers, mathematical equivalence PASS.
- Real IBM Fez / Heron hardware: four jobs, three comparisons, 176,000 individual measurements (88,000 per arm).
- Joint success: 3,837/11,000 vs 1,743/11,000; 7,690/22,000 vs 3,335/22,000; 19,669/55,000 vs 9,074/55,000. Total 31,196/88,000 vs 14,152/88,000 = 35.45% vs 16.0818%; +19.3682 percentage points. These are workload joint success rates, not device-wide gate fidelity.
- Complete preserved evidence ZIP SHA-256: `c479fd0b504cbaf4da814e06cc0c48acebfcf3b67787623d7151e8b5f5d19e2e`.
- NFT 004 commitment SHA-256: `7f5383fc8e9825e5ba72e4ac7a5548656eb4220efc4256d194fc2f5042987fea`. 89 unique committed records; 89/89 matched before deployment. Existing evidence ZIP reused, not duplicated.
- NFT 004 receipt hex file SHA-256: `b8e97543eeeaf0db3a5a99d46802fdb43d7b8b190fb3a86fa98379475253e749`.
- Parano1d collection serial 4, block 441960, transaction `a052d0840a35a6a61dae03222a092dc0cb223d069f15e5688ac687674ff2777b`. Wallet reports canonical and Merkle PASS; receipt byte integrity and identifier presence checked; independent blockchain authentication not performed.
- Local consolidated preservation and receipt preservation were reported PASS by owner. No new claim of local access or backup. Previously frozen local archives and NFTs 001–004 remain untouched.

## Next study: QS-HERON-054A — windowed reversible arithmetic feasibility
Read-only baseline review at the frozen revision:
- `research/quantumshield/heron_math/MODULO_11_ELLIPTIC_CURVE_RESEARCH.md`
- `research/quantumshield/heron_math/elliptic_curve/scalar_multiplication_11.py` (published SHA-256 `de04f361a1bec24f42bd10efaf1efdf06d36f99f27e999dfa5ef05088bd7f368`)
- `research/quantumshield/heron_math/elliptic_curve/controlled_translation_11.py` (published SHA-256 `48672fe593acceef7de57fa596656ddd98915feb509986891bcce89cabd55a1d`)

Baseline: synthetic educational curve y² = x³ + 2x + 7 mod 11, order 7, G=(6,2). Three scalar bits, nine-bit canonical point, 68 workspace qubits; 80 logical qubits, 151,523 abstract gates and depth 135,821 for scalar multiplication. Three controlled translations (G, 2G, 4G); each uses two complete point-addition calls with compute/swap/inverse translation to clear workspace.

Hypothesis: group the low two scalar bits into a coherent public-reference selection, then perform clean reversible translation. Compare against the existing one-bit implementation with the same mathematical transformation and preserved inputs. Public reference points may be precomputed from the educational generator, but the accumulator must still undergo actual reversible arithmetic rather than a scalar-output lookup; include selection, inverse selection, ancilla clearing, and any extra workspace in resource accounting. Do not claim a gate reduction before constructing and measuring the candidate. Preserve all eight representable scalar values and all seven canonical starting points, including infinity; require forward/inverse and coherence checks. No public-key recovery or production cryptographic attack.

Stages:
1. Offline candidate cost/feasibility review on F11, retaining original source unchanged.
2. New versioned candidate only if justified, same-problem forward/inverse and coherence validation, comparison of qubits/depth/gates including full selection costs.
3. If validated and beneficial, QuantumShield hands the mathematical circuit to existing QSmartSelect for Heron-native compilation and calibration-aware selection. No physical submission without explicit owner approval.
4. Decide larger-field progression after the window study. Earlier F11 scientific report proposed F13, while prior checkpoint notes F17; retain both as deferred alternatives until a scale-up decision, rather than silently changing the roadmap.

Status: milestone frozen; 054A planned, not yet experimentally tested. No paid jobs submitted; no new NFT. Preserve original eight-phase roadmap and existing project paths.
