# QNOID — F11 IBM Heron routing hardware audit

30 December 2026 | IBM Fez | job `dcql3t0q40ec73fuc7o0` | read-only comparative audit.

## Executive conclusion

The new QSmartSelect-selected 584-entangler circuit remains mathematically correct and improves every recorded aggregate compile-time resource proxy against the IBM automatic 634-entangler in-place control, but loses on the primary physical joint-success endpoint (115 versus 156 correct outputs of 30,250). It improves the previous QSmartSelect selection slightly (107 to 115 correct outputs). Do not treat the compiled score as a fidelity prediction or claim a hardware win.

The 584 candidate is IBM's automatic compiler at seed 41, selected by QSmartSelect's multi-seed search. The reference IBM circuit is the same automatic compiler at seed 7; the original QSmartSelect circuit uses a restriction to independently selected hardware-region qubits and seed 7. There is no separate proprietary router in the new arm. The same backend, fractional gate target, optimisation level, workload, preparation/readout logic, execution configuration, and shots were used. Actual internal pass choices are not recorded.

All three whole-archive SHA-256 fingerprints and embedded file manifests match. 363 submitted PUBs were decoded from exact native QPY streams and checked against the input/output mapping, and their expected results were independently recomputed. All 90,750 raw bitstrings were recounted and agree with the saved per-input and aggregate results. The two historical control gate streams (including global phases) equal those in the prior hardware archive. The new core matches the exact selected QPY from the routing archive. The logged calibration has zero used-operation changes and zero missing non-RZ error properties. All three use 11 physical qubits and no extra routing workspace. Full native valid-subspace validation was already completed before hardware execution. No new IBM jobs were submitted.

## 1. Recorded execution and compiler settings

| Setting | IBM automatic in-place | Old QSmartSelect | New selected |
|---|---|---|---|
| Workload | Same 76 logical gates | Same | Same |
| Logical / active physical qubits | 11 / 11 | 11 / 11 | 11 / 11 |
| Backend | ibm_fez (IBM Heron) | Same | Same |
| Qiskit / runtime | 2.6.3 / 0.53.0 | Same | Same |
| Fractional target | CZ, RZZ, RX; SX, X, virtual RZ also used | Same | Same |
| Optimisation level | 3 | 3 | 3 |
| Seed | 7 | 7 | 41 |
| Initial layout | Automatic | Fixed calibration-selected layout | Automatic |
| Routing / layout method override | None specified | None specified except fixed initial layout | None specified |
| Input order | Seed 90750, shuffled pairs and rotating arm order | Same | Same |
| Initialization | On | On | On |
| Dynamical decoupling | Off | Off | Off |
| Gate / measurement twirling | Off / off | Same | Same |
| Shots | 121 inputs × 250 = 30,250 | Same | Same |
| Calibration drift / missing non-RZ gate properties | 0 / 0 | Same | Same |

The actual job reported 27.7743 seconds aggregate circuit execution, 31 QPU charge seconds and 0.510016 resource units (usage status pending in recorded response); IBM does not break down this job metric by arm. Job-level scheduling and pulse implementation are not saved. Same recorded calibration does not guarantee constant instantaneous physical noise across the run.

## 2. Exact native gate and routing settings

| Metric | IBM 634 | Old 728 | New 584 |
|---|---:|---:|---:|
| Total native gates | 2685 | 2788 | 2479 |
| CZ | 207 | 424 | 201 |
| RZZ | 427 | 304 | 383 |
| RX | 822 | 706 | 748 |
| RZ | 916 | 761 | 851 |
| SX | 257 | 576 | 265 |
| X | 56 | 17 | 31 |
| Total entanglers | 634 | 728 | 584 |
| Depth | 1442 | 1416 | 1347 |
| Entangling dependency depth | 518 | 552 | 484 |
| Calibrated error sum proxy | 1.562813 | 1.881029 | 1.431742 |
| Entangler-only error sum | 1.295088 | 1.526400 | 1.176953 |
| Sum of target gate durations (µs) | 70.352 | 80.680 | 64.768 |
| Dependency critical-path target-duration proxy (µs) | 47.728 | 50.400 | 44.408 |
| Identified swap-equivalent isolated blocks | 103 | 123 | 79 |
| Entanglers in these blocks | 309 | 369 | 237 |
| Undirected connections used | 10 | 10 | 10 |

Critical-path estimates use per-operation target duration without IBM scheduling, buffers, measurement or initialization; not actual hardware latency. Swap-equivalent blocks are identified by operator-Schmidt rank of isolated runs, not asserted to be compiler SWAP logs. RZZ(pi/8) count 2 and RZZ(pi/4) count 66 in each; RZZ(pi/2) count 359 / 236 / 315. The target returned a uniform 68 ns calibration duration for the used CZ/RZZ operations and 24 ns for the used RX/SX/X operations. This does not establish physical angle-dependent pulse durations/errors. Full gate use, angle histograms and per-edge calibrations are in the CSVs.

## 3. Layout and readout

The 584 circuit reuses 10 of 11 physical qubits with IBM's incumbent. It replaces physical 92 with 108 and changes the ordered initial and final mappings substantially. The older 728 arm uses an entirely different region.

| Logical output bit | IBM physical output | Old physical output | New physical output | IBM readout error (%) | Old readout error (%) | New readout error (%) |
|---|---:|---:|---:|---:|---:|---:|
| a0 | 98 | 116 | 110 | 0.54 | 1.64 | 0.55 |
| a1 | 112 | 122 | 113 | 0.76 | 0.39 | 18.47 |
| a2 | 109 | 141 | 119 | 0.72 | 1.57 | 0.92 |
| a3 | 113 | 143 | 118 | 18.47 | 0.48 | 0.52 |
| b0 | 92 | 120 | 108 | 1.31 | 1.76 | 0.56 |
| b1 | 110 | 101 | 112 | 0.55 | 3.44 | 0.76 |
| b2 | 111 | 142 | 111 | 0.95 | 0.31 | 0.95 |
| b3 | 118 | 140 | 114 | 0.52 | 1.22 | 0.56 |
| workspace 0 | 91 | 121 | 109 | 3.23 | 0.68 | 0.72 |
| workspace 1 | 119 | 136 | 98 | 0.92 | 0.87 | 0.54 |
| workspace 2 | 114 | 123 | 91 | 0.56 | 1.20 | 3.23 |

Overall mean calibrated readout error is 2.593%, 1.232%, 2.526%; the new arm's average improved slightly, but both automatic arms retain q113 (18.47% calibrated measurement error), mapped to different logical bits. The archive contains only scalar measurement errors, not directional assignment matrices; no readout-only causal attribution is possible.

## 4. Physical gate use and output-role diagnostic

The IBM incumbent's most heavily used link is 111–112, 131 entanglers; new 584 shifts its most-used link to 110–111, 128 entanglers (104 previously). Link 109–110 increases from 29 to 81 entanglers, while 113–114 falls from 52 to 20. The old 728 arm's highest accumulated error proxy is link 122–123 (0.3054). The individual link and native gate calibrated properties are provided in the CSVs.

| Output-role diagnostic | IBM 634 | Old 728 | New 584 |
|---|---:|---:|---:|
| Entangler incidence on final physical workspace wires | 168 | 657 | 285 |
| Entangler incidence on final physical reduced-result wires | 487 | 208 | 518 |
| Incident calibrated error sum on final workspace wires | 0.4652 | 1.6314 | 0.7026 |
| Mean observed workspace bit error | 46.833% | 43.946% | 47.070% |

The new compilation increases workspace-output physical-wire participation by 69.64% and incident error proxy by 51.0% relative to IBM despite lowering global error. The new workspace final physical wires q109/q98/q91 have 144/110/31 entangling incidences, whereas IBM's q91/q119/q114 have 80/36/52. A physical-wire incidence records participation on a wire ending as an output; it is NOT the dynamic logical-qubit history across SWAP-like routing. An entangler incident to two wires is counted at both endpoints. This diagnostic is suggestive, not a validated standalone predictor: the earlier QSmartSelect arm has much larger workspace incidence yet higher workspace-clean probability.

## 5. Recounted hardware outcomes

| Metric | IBM 634 | Old 728 | New 584 |
|---|---:|---:|---:|
| Preserved a register exactly correct | 12.813% | 6.734% | 14.932% |
| Reduced b register exactly correct | 8.314% | 9.772% | 7.702% |
| Both data registers correct | 439 (1.451%) | 243 (0.803%) | 392 (1.296%) |
| All three workspace bits zero | 4,765 (15.752%) | 5,650 (18.678%) | 4,427 (14.635%) |
| Joint success | 156 (0.516%) | 107 (0.354%) | 115 (0.380%) |
| Workspace clean conditional on arithmetic success | 35.535% | 44.033% | 29.337% |
| Mean Hamming distance, 11-bit word | 4.9645 | 5.1515 | 4.9042 |
| Inputs with zero joint successes (of 121) | 40 | 51 | 46 |

New 584 versus IBM: -41 joint successes, -0.13554 percentage points. New 584 had more joint successes on 35 inputs, tied on 35 and lost on 51. The difference among the 11 inputs with a=8 is 5 vs 24 correct shots (post hoc, not a new benchmark). The new selection improves preservation of a, but loses on b and conditional clean workspace. These are directly observed failures, not isolated physical noise channels. Wilson intervals are descriptive and shot-level; the paired-input bootstrap interval for the new-minus-IBM difference is [-0.248, -0.026] percentage points, resampling 121 input pairs; it does not adjust for temporal noise, shared shots or device drift and cannot establish general superiority. All valid inputs are present.

## 6. Next selection hypothesis — use already compiled alternatives

No hardware settings difference explains the observed ranking; the global proxy is incomplete. Do not change scores by fitting three arms or discard the IBM incumbent. Add separate readout-role/maximum penalties, gate exposure on reduced-result and workspace wires, and a duration/coherence-aware proxy where actual T1/T2 and asymmetric readout calibrations are available. Those additional measurements, pulse schedules, live crosstalk, concurrent execution effects and drift-adjusted noise are not in these archives. Obtain them as future metadata only if needed, not by claiming a causal result today.

The saved search already contains attractive candidates, so no further compilation is required to consider them:

| Candidate | Entanglers | Depth | Gate-error proxy | Final workspace-wire entangler incidence | Final workspace-wire incident error proxy | Status |
|---|---:|---:|---:|---:|---:|---|
| IBM seed 7 | 634 | 1442 | 1.5628 | 168 | 0.4652 | Physically tested |
| Automatic seed 41 | 584 | 1347 | 1.4317 | 285 | 0.7026 | Physically tested |
| Automatic seed 13 | 597 | 1372 | 1.4633 | 217 | 0.4989 | Fully validated, hardware untested |
| IBM-region weighted layout 1, seed 7 | 629 | 1364 | 1.4781 | 164 | 0.3607 | Compiled, full native validation pending |
| Automatic seed 67 | 619 | 1356 | 1.5336 | 163 | 0.3578 | Compiled, full native validation pending; high-readout-error q113 ends in workspace |

The 629 candidate is a useful balanced challenger: same physical region as IBM 634, lower entanglers/depth/proxy than incumbent, lower workspace and reduced-result wire incidence, and q113 is not a final workspace output. Test hypothesis after full native validation, not yet a replacement or hardware winner. The 597 is already fully validated and is also an efficient challenger. Retain incumbent as matched physical control; introduce a role-aware multiobjective shortlist and limited explicit pilot, then validate on held-out calibrations rather than assuming a proxy guarantees fidelity.

## Files

- AUDIT_RESULTS.json: exact metrics, recorded options, job metadata, and recount.
- PHYSICAL_GATE_PROPERTIES.csv: every used native gate/physical-qubit tuple, counts, target errors and durations.
- PHYSICAL_EDGE_COMPARISON.csv: every used link, entangler split, accumulated error and duration.
- OUTPUT_BIT_AND_QUBIT_COMPARISON.csv: ordered input/output maps, individual readout and observed conditional bit errors.
- OUTPUT_ROLE_COMPARISON.csv: grouped output-role diagnostics.
- NATIVE_GATE_ANGLES.csv: every observed parameter angle bucket (units of pi).
- PER_INPUT_MEASUREMENTS.csv: 363 input-arm rows independently recounted.
- ALL_TARGET_OPERATION_PROPERTIES.csv: complete supplied routing target error/duration table.
- SAVED_ROUTING_CANDIDATE_DIAGNOSTICS.csv: all 19 candidates and two preserved references, scored read-only.
- compare_evidence.py, qpy_reader.py, routing_blocks.py: reproducible audit code (requires numpy, no Qiskit SDK or credentials).
- SHA256SUMS.txt: audit artifact fingerprints.

Original user archives are unchanged and not duplicated into this audit package. Run `python compare_evidence.py <folder-containing-three-source-ZIPs>` in an isolated copy to reproduce the computations.
