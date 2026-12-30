# QSmartSelect v2.1.0 — research checkpoint
**30 December 2026, 23:22 UTC | IBM Fez (Heron) | Qiskit 2.6.3**

## Software status and workflow

The locally installed research standard is QSmartSelect Routing v2.1.0. It
retains the v2.0.0 bounded routing selector and adds conditional exact CZ and
fractional RZZ KAK synthesis. On 30 December the owner reported 10 routing
policy, 10 native policy and 3 actual SDK tests passing. These are the reported
installation results, not a new hardware experiment or certification of all
workloads. The versioned source and installation packages are preserved
unchanged; later experiments did not qualify for adoption. The original
SmartSelect and all earlier versions remain available.

QuantumShield defines and fingerprints the mathematical workload; QSmartSelect
selects and optimises an equivalent implementation for the calibrated target;
QuantumShield validates the returned exact QPY and mapping and manages approved
execution. The installed QSmartSelect optimiser never submits physical hardware jobs. The
conservative v2.1 rule requires a strict reduction in native entanglers without
regression in depth, total and two-qubit calibrated error proxies, duration
proxy or maximum two-qubit error, complete target support, and full semantic
validation. The incumbent remains the fallback. The strict compile policy is
not a claim that such a candidate improves physical fidelity.

## Replicated improvement: native synthesis on a generic medium mirror

| IBM job | Original joint return | Fractional KAK | Difference |
|---|---:|---:|---:|
| dcqngim0csbc73fij0a0 | 9.675% | 21.875% | +12.200 pp |
| dcqni70q40ec73fugp6g | 9.250% | 21.375% | +12.125 pp |
| dcqnisoq40ec73fugqmg | 8.350% | 18.225% | +9.875 pp |
| Pooled matched arms | 1091/12000 (9.092%) | 2459/12000 (20.492%) | +11.400 pp |

40,000 total measurements (24,000 directly matched original/fractional shots);
11 logical + one routing wire; same physical map; 108 to 72 native entanglers
in the mirror; depth 328 to 314. The CZ-only screening variant was 12.85%.
Each fractional contrast's descriptive interval excluded zero. The routing-wire
zero metric declined from 94.017% to 92.625% pooled, so the improvement is not
uniform across metrics. This is a generic fixed-workload mirror test, not an
IBM automatic compiler comparison or a general claim about arithmetic accuracy.
The full original archive and separately produced audit are linked in the
evidence index. The installed generic v2.1 adapter is not the original research
runner; its opportunities and results can differ.

## Routing study and negative evidence

Earlier F11 modular-adder trials compared three exact 11-qubit in-place
implementations. The 584-entangler search candidate improved the 634-entangler
IBM automatic count (compile proxy), but in the paired 90,750-measurement job
IBM achieved 156/30,250 versus 115/30,250 for the new route. A balanced follow-up
achieved 168/30,250 IBM, 52/30,250 seed13 and 137/30,250 region1. Native gate
count, error proxy and SWAP counts alone do not reliably predict experimental
joint success.

| Investigation | Result and decision |
|---|---|
| Layout trace (2, 5, 7, 11 logical qubits) | Reproduced actual archived F11 routes; diagnostic comparisons only. |
| VF2PostLayout | No strictly better reported error proxy at any tested width. |
| SABRE | 35 versus 68 SWAPs on the 11-qubit generic routing-only diagnostic for the archived versus new joint layout. Not a native count or hardware result. |
| SWAP exposure, 5 logical qubits | 41.9% unscored versus 26.8% exposure-selected return; no adoption. |
| SWAP exposure, 11 logical + routing wire | Deep mirror near the floor (0.075% versus 0.05%); lower exposure improved routing-wire cleanliness only. |
| 11-qubit depth sweep | 47.4/47.05%, 9.15/9.10%, 1.4/1.2% joint return, higher/lower exposure. No same-depth notable improvement; stopped after screen. |
| Medium mirror fractional KAK | Replicated +12.2, +12.125, +9.875 pp. Conditional synthesis policy installed v2.1.0. |
| Generic v2 vs v2.1 benchmark | Six of six workloads fully validated at 2, 5, 7 and 11 logical qubits; no distinct improved v2.1 output. |
| Synthesis stage diagnostic | Two matched fully validated equal-count heldout candidates; early synthesis variants not admitted. |
| Post-native hardware pilot | 24,000 measurements, 12.05% incumbent, 13.075% CZ, 13.10% fractional, 13.525% IBM auto; no notable gain, no confirmation jobs. |
| KAK pre-final optimisation | Original guarded attempt rejected unexpected layout pass; fixed-identity retry completed, no material validated strict gain. |
| Translation-stage CZ hardware pilot | 12,000 measurements: 41/4000 incumbent vs 24/4000 candidate, 1.025% vs 0.60%; no positive signal. |
| Commuting-block consolidation | 110 and 62 incumbent entanglers unchanged; best equal-count archived depth 263, not fully validated. |
| Three-wire routing windows | 18 windows with abstract estimate 54 saved; final count unchanged at 110, depth 281, error proxy 0.300831, duration 9.412 μs. Heldout unchanged at 62. Not fully validated as no lower count. |
| Logical pre-routing optimisation | Matched incumbent 110/62 entanglers. Original logical heldout estimate 90 reduced to 50 by fusion, but final count increased to 70 in matched fixed-layout compilation. No lower-count validated candidate. |

The most recent three investigations and the pre-final compile diagnostic
submitted no hardware jobs. No research branch after the v2.1 installation was
promoted to the standard. A compiler-only PASS certifies completion/evidence,
not physical performance. No new NFT is claimed or minted in this checkpoint;
NFT 004 remains the separate previously anchored F11 comparative study.

## Current checkpoints and reproducibility

The evidence index distinguishes (1) complete original archives directly
included, (2) exact available selected summaries/audits with the original
archive independently fingerprinted but not included, and (3) owner-reported
archive paths and SHA-256 strings whose actual ZIP bytes are not available in
this publication session. For (3), narrative outcomes above are based on the
owner's console reports; no independent raw-file validation is asserted.
An archived fingerprint is an integrity commitment, not a proof of scientific
correctness. The original exact runner packages, versioned source/test files,
and available research audits are preserved. Review the evidence index
for each specific status. Avoid publishing authentication credentials or
raw chat transcripts.

The authorised late-evening research campaign was capped at 3 RUs; reported
completed usage is 0.624454 RU and remaining allowance is 2.375546 RU. This
accounting excludes earlier hardware experiments and is not an assertion of
current account balance. No additional IBM jobs are authorised by publication.

**Resume point:** inventory suitable CNOT/RZ parity-network sections for
potential phase-polynomial synthesis before implementing another research
candidate. Reuse these exact archived generic workloads; first preserve
and inspect the source, then compare against matched original compilations.
Do not repeat completed diagnostics or automatically replace the installed
standard. No further experiment has been launched.

## Source and evidence

- [v2.1.0 standard](https://github.com/MikeyNoid/QNOID/blob/main/docs/standards/QNOID_QSMARTSELECT_NATIVE_STANDARD_v2.1.0.md)
- [v2.0.0 standard](https://github.com/MikeyNoid/QNOID/blob/main/docs/standards/QNOID_QSMARTSELECT_ROUTING_STANDARD_v2.0.0.md)
- [Evidence and original package inventory](EVIDENCE_INDEX.json)
- [Original runner and standard packages](https://github.com/MikeyNoid/QNOID/tree/main/research/qsmartselect/research_archive/2026-12-30/runner_packages)
- [Research audits](https://github.com/MikeyNoid/QNOID/tree/main/research/qsmartselect/research_archive/2026-12-30/audits)
