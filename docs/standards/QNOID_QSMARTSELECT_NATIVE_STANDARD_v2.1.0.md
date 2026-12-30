# QSmartSelect native routing and synthesis standard v2.1.0

30 December 2026. Approved standard candidate stage; installation requires the
established local Qiskit 2.6.3 and IBM Runtime SDK offline tests.

## Workflow
1. Mathematical workload owner defines and fingerprints its original bound
   unitary workload. The existing QuantumShield v1 request format is unchanged.
2. QSmartSelect applies the preserved routing v2.0.0 search and requires a full
   semantic validation for the routed incumbent. If none passes, stop.
3. The incumbent's exact native core is partitioned into contiguous blocks of
   at most two wires, with barriers retained as boundaries; maximum 5,000
   blocks. Evaluate the unchanged block, exact CZ KAK and exact fractional
   RZZ KAK. Fractional-enabled candidate may select either CZ or fractional
   synthesis. Use Qiskit's decomposition algorithms, not a new proprietary
   decomposition. No re-routing, no physical permutation changes, no
   approximation, no workload-specific or benchmark-specific constants.
4. Independently verify each changed local matrix, align its global phase,
   confirm the native target supports every operation on its ordered physical
   wires (including parameters) and require complete finite calibrated
   operation error and duration properties. Reject unsupported RZZ angles.
   Rank blocks by native entanglers, error sum, depth, then gate count.
5. An alternative must strictly reduce total native entanglers; depth, error
   sums (total and two-qubit), earliest-start duration proxy and largest
   two-qubit error may not increase. Maximum two-qubit error must also be
   <=0.015. These latter duration/max-error criteria are conservative additions
   to the research admission criteria. No missing properties substituted
   with zero. Retain original if no alternative passes.
6. Serialize exact QPY, reload it, check initial/final layouts, compact region,
   physical operation support, calibrated metrics, and repeat complete
   workload-specific semantic validation. Only PASS_FULL_VALID_SUBSPACE
   authorizes a compile-only recommendation. Partial probe checks cannot
   qualify. Calibration snapshot must match before and after selection.
7. Compare validated candidates and select by native entanglers, total
   error proxy, depth, then gate count. Preserve incumbent as fallback and
   return exact bytes, candidate deep diagnostics, fingerprints, and both
   layouts. QuantumShield receives the recommendation, independently
   validates its own execution plan and manages approved hardware execution.
   This module never submits hardware jobs or accepts API credentials.

Standard entry points (new workflows):
- research.qsmartselect.integration.workload_selection_v2_1.select_workload
- research.quantumshield.software.QS002.ecdlp_framework.integration.qsmartselect_workflow_v2_1.optimise

The new wrapper reuses the existing routing v2 code unchanged. The
generic adapter consumes a post-routing native circuit, whereas the research
runner synthesised separately archived routed-forward/inverse blocks. The
new adapter is not an exact rerun of the research experiment and may find
different local decomposition opportunities. Existing callers pinned to v2.0.0
continue to operate unchanged; explicitly call the v2.1 entry point for new
workflows. No automatic replacement of historical imports or NFT records.

## Evidence
Original archive SHA256:
1376e8c8a855268e43618545fab847bbba52657153e49bddde247ae178530b10
Independent audit archive SHA256:
78c06b06cb5ffdf6773347fd4837af0dfecae532d348285bf025bc063ad24afc

11 logical + one routing wire generic medium mirror (IBM Fez), unchanged map.
40,000 measurements in three jobs, 24,000 directly matched original and
fractional arms. Joint success 1091/12000 (9.092%) vs 2459/12000 (20.492%),
+11.4 percentage points. Gains +12.2, +12.125 and +9.875 pp. All three
descriptive intervals excluded zero. Entanglers 108 to 72 (46 CZ, 26 RZZ);
depth 328 to 314; total gate-error proxy 0.427626 to 0.263461; duration proxy
10.752 to 7.432 microseconds. Routing wire zero declined 94.017% to 92.625%.
No universal hardware performance assertion; same device/calibration window,
not an IBM auto control or arithmetic-specific improvement. Total campaign
usage reported 0.392304 of 3 RUs. No additional hardware jobs for installation.

## Installation and regressions
Versioned immutable local source snapshot under
development_archive/standard_software/QSmartSelect-Routing-v2.1.0.
Exact prior v2 source pins are independently verified and copied only from
the existing installed v2 standard. The original research archive is
re-fingerprinted in place, not duplicated. The new files are verified against
the package manifest. Installation runs the pure policy suite and actual
local SDK synthesis, target/mapping/QPY and coherent checks on generic
2/5/7/11-qubit fixtures, plus the preserved routing regression suite.
No cloud SDK was available during preparation; local SDK checks are mandatory
and an installation only becomes PASS if all of them succeed.
No Github/dashboard publishing or changes to existing research/NFT files.
