# QNOID next arithmetic research priorities — 30 December 2026

Owner approved prioritising mathematical formulas before scaling. This is an additive research-planning checkpoint following NFT 004 (frozen revision 209ea79bbf7b058afb3d941bb9f82adbde4a0196) and the subsequent window-study checkpoint 293d90c5abcdc37f7c156792c13a2f03fd21f00b. No previously published evidence, mathematical module, software interface or NFT is modified.

## Ordered research
1. Reversible modular inversion improvements on F11.
2. Complete point-addition formulas.
3. Projective/Jacobian alternatives, including canonicalisation, exceptional cases, reversible workspace cleanup and relative phases.
4. Windowed reversible scalar multiplication/reference-point optimisation (previous QS-HERON-054A scope retained; now follows inversion/point-formula review).
5. Adaptive inverse optimisation in QSmartSelect, without changing QuantumShield → QSmartSelect → QuantumShield ownership. F13 next planned scale-up; F17 after F13.

## Existing F11 inversion review (read-only)
Existing source: research/quantumshield/heron_math/prime_field/optimised_inversion_11.py; previously published SHA-256 ea440569a7f04b44a7e4e7e73e808ce1177176fe682875b5febf9fc1bd1d5aa9.
Contract: |a,z,0> maps to |a,(z+a^9) mod 11,0> for canonical field inputs, with zero contribution at a=0. The source computes a^2, a^4, a^8; accumulates a^8*a into z; coherently uncomputes intermediate values. This involves three forward square calls, one multiply-accumulate and three reversed square calls. Historical published logical resource report: 28 qubits, 4,024 abstract gates, depth 3,723; 121 reported forward and 121 inverse valid-domain cases, five sparse coherent trials. Existing affine-slope module calls inversion and its inverse around multiplication, with historical 36 qubits, 8,616 logical gates, depth 7,972. These are historical logical resource profiles, not native device results.

The next feasibility comparison should investigate bounded reversible Euclidean arithmetic against this existing Fermat-power circuit, including fixed iteration bounds, zero handling, recorded decisions and clean uncomputation. Compare complete equivalent accumulator contracts, not isolated classical arithmetic costs. Check 121 canonical (a,z) cases, inverse recovery, coherent amplitudes/relative phases, clean workspace, gate depth and qubit count. Include control and branch-history cost. Do not introduce scalar-output lookup shortcuts or claim a gate advantage before the comparison. No new hardware jobs or new NFT. Implementation/validation pending.

## Future QSmartSelect research references
- Akira Kitaoka, Outperformance Inverse Optimization (2026 preprint): https://arxiv.org/abs/2610.09890
- Cai et al., Efficient Online Inverse Optimization with O(d) Regret (2026 preprint): https://arxiv.org/abs/2609.13440

Explore learned objective weights and online calibration adaptation using existing evidence, appropriate independent selection-decision units and held-out workloads/calibrations. 401,000 total physical measurements in the 012 and 053 studies are not 401,000 independent choices. Neither method is established as an improvement to QSmartSelect until validated. Reverse-mode AD is optional for differentiable models; Jordan curve theorem/reverse mathematics is not a direct finite-field arithmetic optimisation and is deferred outside the immediate program.

No changes to the eight-phase roadmap or preserved evidence. Existing validated QSmartSelect/QuantumShield integration remains the execution interface; no IBM submission without explicit approval.
