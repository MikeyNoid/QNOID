# QNOID — QSmartSelect layout and routing trace audit

Date: 30 December 2026. Status: read-only analysis, no new hardware jobs, no production software changes.

## Evidence verification

Source: QNOID_Layout_Routing_Trace_20261230T200329245804Z.zip
SHA-256: 69a839dabcbbccfbf5286e3fb5d170a3bf1f99b00fb616efeb392e7881b7ad4d

Verified archive CRC, 191 of 191 manifest fingerprints, and exact inventory of 192 entries including SHA256SUMS.txt. Saved report records Qiskit 2.6.3, identical archived operation calibration, and three historical F11 core reproductions matching ordered native instructions, global phase and initial/final maps. The present audit checks the evidence of these reproductions; it does not rerun the SDK.

## Synthetic width comparison

The same diagnostic circuit family at each width was compiled with the Qiskit automatic preset (seed 7) and the existing QSmartSelect v2 bounded search. The latter includes automatic and fixed-layout candidates. There are 86 synthetic traces, 24 automatic and 62 fixed. 85 candidates passed the compilation eligibility filter; the 11-qubit auto seed 13 exceeded the compact validation budget. No new candidate was certified as an executable mathematical recommendation.

| Width | Auto VF2Layout result | Auto route SWAPs | Selected fixed route SWAPs | Auto VF2PostLayout passes | Fixed VF2PostLayout passes | Auto / best native entanglers | Auto / best depth | Auto / best error proxy |
|---|---|---:|---:|---:|---:|---|---|---|
| 2 | SOLUTION_FOUND | 0 | 0 | 1 | 0 | 2 / 2 | 13 / 13 | 0.00388813 / 0.00388813 |
| 5 | NO_SOLUTION_FOUND | 17 | 17 | 2 | 0 | 68 / 68 | 169 / 159 | 0.15757100 / 0.15167120 |
| 7 | NO_SOLUTION_FOUND | 36 | 36 | 2 | 0 | 123 / 121 | 261 / 259 | 0.28616695 / 0.28006154 |
| 11 | NO_SOLUTION_FOUND | 35 | 35 | 2 | 0 | 110 / 110 | 285 / 283 | 0.32283296 / 0.32080830 |

Sources within archive: width_02, width_05, width_07, width_11: SUMMARY.json, V2_DIAGNOSTIC_REPORT.json, trace_01.json (automatic seed 7), trace_08.json (2/5/11 best), trace_19.json (7 best). SWAP counts are at the routing pass, before native decomposition. They are not extra native operations to add to the entangler totals.

All 24 automatic traces run VF2Layout and VF2PostLayout; all 18 automatic traces at widths 5/7/11 invoke SabreLayout. None of 62 fixed traces invokes VF2Layout or VF2PostLayout. Fixed traces at widths 5/7/11 invoke SabreSwap. At width 2, no routing is required. The best fixed candidates at all widths use the final automatic incumbent region; the 11-qubit diagnostic uses 12 active physical qubits for 11 logical qubits. Original greedy region pool contains the automatic active region at width 2 but not widths 5/7/11; at width 11 the original pool contains only 11-qubit subsets, so the 12-active-qubit result is not directly comparable without accounting for that extra routing qubit.

For widths 5, 7 and 11, auto_region_seed7 and auto_region_seed13 are byte-identical respective QPY payloads. The 5 and 11 improvements are not uniquely attributable to changing the seed; the fixed starting layout and resulting different pipeline matter. The 7 winner uses workload-weighted ordering. Count/deduplicate exact QPY before expensive validation.

## Observable automatic remapping

Initial logical-qubit placements extracted from VF2Layout or SabreLayout; subsequent maps obtained by composing the exposed VF2PostLayout physical permutations in chronological order. All five composed maps agree with the recorded final initial-layout field in the compiled QPY summaries. These are initial logical-to-physical maps after remapping, not output readout permutations.

| Case | First layout | After post-layout stage 1 | After final post-layout stage |
|---|---|---|---|
| 2 | [132,131] | [131,132] | [131,132] |
| 5 | [77,85,84,86,87] | [98,111,112,110,109] | [98,111,110,112,113] |
| 7 | [86,87,97,88,78,89,85] | [98,111,112,110,118,109,91] | [112,111,98,110,118,109,113] |
| 11 diagnostic | [28,27,26,25,37,45,47,48,49,38,29] | [90,89,88,87,97,107,109,110,111,98,91] | [151,138,131,132,133,134,139,155,154,153,152] |
| F11 adder | [107,111,112,118,108,110,98,129,106,109,128] | [107,111,98,118,108,110,112,129,106,109,130] | [91,113,119,110,98,112,114,109,92,111,118] |

## Historical F11 adder (76 logical gates)

| Compiled case | Layout passes | Routing SWAPs | Native entanglers | VF2PostLayout passes |
|---|---|---:|---:|---:|
| IBM automatic | VF2 fails, SabreLayout | 142 | 634 | 2 |
| Original QSmartSelect fixed | SetLayout, SabreSwap | 194 | 728 | 0 |
| Balanced fixed 629 | SetLayout, SabreSwap | 157 | 629 | 0 |

Sources: actual_F11/IBM_auto_TRACE.json passes 13,15,17,261; actual_F11/QSmartSelect_original_TRACE.json pass 18; actual_F11/balanced_629_TRACE.json pass 18. IBM used 52 fewer routing SWAPs than original QSmartSelect (26.8% reduction relative to 194). The final remapping changes the initial region; the original 44-region greedy pool did not include IBM's final 11-qubit region. The balanced fixed candidate reduced native entanglers despite 15 more routing SWAPs than IBM; native synthesis and optimisation also affect entangler count. Prior measured joint success favors IBM automatic over balanced 629 in its paired experiment (168/30250 versus 137/30250), so reduced gate counts are not a measured performance guarantee.

## Proposed next engineering standard (not implemented or certified)

1. Retain the full hardware-wide automatic preset as a mandatory candidate path. Allow VF2Layout, SabreLayout and both VF2PostLayout stages where the preset supports them.
2. Keep workload-weighted fixed-layout candidates as an additional branch. Investigate a deliberate, separately labelled post-routing/native re-embedding branch for those candidates; do not assume that forcing a pass into the preset preserves compatibility or layout semantics.
3. Preserve actual initial/final maps including routing workspace, exact QPY fingerprints, complete calibration coverage, and mathematical equivalence gates. Never use the pre-remap map for measurement.
4. Preserve and compare every candidate with baseline; avoid repeat validation of byte-identical cores. Do not rank native gate count alone as an indicator of hardware accuracy.
5. Evaluate additions first on the existing generic diagnostic family and non-cryptographic workloads (compile-only plus mathematical validation). Only change or promote a software standard after the proposed approach is validated, and independently evaluate hardware accuracy before claiming superiority.

## Limitations

The callbacks expose pass name, routing SWAP counts, stop reasons, selected maps and gate/depth snapshots, not every internal search trial or scoring term. The audit shows association and exact historical reproduction; it does not isolate causality of a single pass or establish general hardware performance. No hardware execution or changes to existing research, archived evidence or software were performed in this audit.
