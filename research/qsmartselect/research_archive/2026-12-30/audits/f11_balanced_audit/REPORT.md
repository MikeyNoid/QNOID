# QNOID F11 — cross-experiment output-bit diagnostic v1.0.0
30 December 2026

## Evidence and scope

Independent offline audit of the three preserved 90,750-shot IBM Fez modular-adder comparisons and the associated routing-search archive. All four source ZIP fingerprints, inventories, per-file SHA-256 checks, job/intent/plan/result bindings and 1,089 submitted QPY gate streams passed. All 272,250 raw bitstrings were recounted against every stored per-PUB and aggregate total. The exact prep and measured physical-to-classical output mappings were checked; the full QPY layout payload was not independently decoded. The original IBM 634 control and original QSmartSelect 728 circuits were confirmed identical across runs; all three searched challengers were matched to their exact original saved QPY instruction streams. The 629 independent validation report is also bound to the submitted plan. No IBM access, resubmission, compilation, alteration of source archives or policy installation.

## Latest matched comparison (30,250 shots per arm)

| Metric | IBM automatic 634 | QSmartSelect 597 | QSmartSelect 629 |
|---|---:|---:|---:|
| Logical gates | 76 | 76 | 76 |
| Native entanglers | 634 | 597 | 629 |
| CZ / RZZ | 207 / 427 | 227 / 370 | 182 / 447 |
| Compiled depth | 1442 | 1372 | 1364 |
| Entangling depth | 518 | 497 | 496 |
| Error sum proxy | 1.562813 | 1.463286 | 1.478091 |
| Dependency-path duration proxy (us) | 47.728 | 45.556 | 45.440 |
| Preserved original operand a | 12.734% | 13.445% | 10.440% |
| Reduced sum b' | 8.499% | 8.086% | 8.291% |
| Arithmetic (both) | 1.494% | 1.306% | 1.150% |
| Workspace zero | 15.825% | 12.007% | 16.512% |
| Joint successes | 168 | 52 | 137 |
| Joint success | 0.555% | 0.172% | 0.453% |
| Arithmetic correct, conditional on workspace zero | 3.510% | 1.432% | 2.743% |

The 629 circuit's observed deficit is principally preservation of operand a (2.294 percentage points below IBM), whereas its reduced-sum rate is only 0.208 points below IBM. Its workspace cleanliness improved by 0.688 points. Operand-a correctness was worse than IBM for 89/121 inputs, better for 27 and tied for 5. For 597, workspace cleanliness fell 3.818 points and was lower on 101/121 inputs. Its three workspace-bit error rates were 51.69%, 50.14% and 49.65%; locally observed bits are nearly balanced even though their ideal value is always zero. This is not an isolated readout test.

## Physical-output comparison (latest job)

| Logical bit | IBM 634 output qubit / error | 597 output qubit / error | 629 output qubit / error |
|---|---|---|---|
| a0 | q98 / 47.48% | q110 / 44.48% | q98 / 48.29% |
| a1 | q112 / 50.01% | q113 / 48.35% | q112 / 48.99% |
| a2 | q109 / 33.06% | q111 / 34.07% | q113 / 43.50% |
| a3 | q113 / 32.26% | q98 / 36.42% | q110 / 34.87% |
| b0 | q92 / 48.71% | q108 / 49.49% | q92 / 48.70% |
| b1 | q110 / 47.22% | q114 / 47.29% | q111 / 48.47% |
| b2 | q111 / 47.29% | q118 / 47.29% | q119 / 47.15% |
| b3 | q118 / 47.53% | q112 / 49.48% | q114 / 47.80% |
| w0 | q91 / 46.93% | q109 / 51.69% | q91 / 45.18% |
| w1 | q119 / 43.49% | q91 / 50.14% | q109 / 42.59% |
| w2 | q114 / 50.16% | q92 / 49.65% | q118 / 48.99% |

The largest 629 vs IBM logical-bit regression is a2 (10.44 percentage points extra observed bit error; q109 -> q113); q113's recorded measurement-error property is 18.47% vs q109's 0.72%. But IBM itself uses q113 for a3, and observed bit error depends on logical role, expected values, circuit history and readout. These observations are not causal proof that moving q113 was responsible.

The 597 implementation has 217 entangler incidences on final workspace wires versus 168 for IBM and 164 for 629. The 629 workspace-role error-weight sum is 0.3607 vs IBM 0.4652, while the a-register physical incident error-weight sum increased from 1.3656 to 1.4555. These are circuit-wide physical-wire incidence statistics, not logical information flow or a noise-channel prediction. A gate can contribute to multiple output-wire groups; sums intentionally double-count endpoints. Selecting solely by total native entanglers, executable depth or calibration aggregate is contradicted by observed rankings.

## Cross-run control and uncertainty

The same IBM 634 implementation produced 149/30,250, 156/30,250 and 168/30,250 successful shots in the three separate runs. Original QSmartSelect 728 produced 74/30,250 and 107/30,250; QSmartSelect 584 produced 115/30,250 in the second run. The initial IBM 616 baseline used a different 79-gate logical circuit and 13 measured physical qubits; it is included for completeness and not treated as the same circuit. No cross-run comparison is treated as randomized or simultaneous.

Latest matched input-pair bootstrap (20,000 resamples of 121 equally weighted input pairs, seed 90750; descriptive, not drift-adjusted): joint-success difference 597 minus IBM -0.3835 pp, 95% empirical interval [-0.4826,-0.2875] pp. 629 minus IBM -0.1025 pp, [-0.2182,+0.0165] pp. Thus 629's point estimate is lower, but this interval includes zero. These results do not establish general superiority of any layout or equivalence. Raw output errors include gates, state preparation, dephasing, correlated errors and readout; individual contributions are not identifiable from these data. Wilson intervals are also descriptive. There is no hardware coherent-phase validation in these basis-state measurements.

## Recommendation

1. Retain IBM 634 as the incumbent for this specific 76-gate F11 workload; retain all other circuits and unfavorable results as evidence. Do not promote a challenger on compilation metrics alone.
2. Introduce **output-role-aware diagnostics** to QSmartSelect's existing candidate ranking as an experimental feature, not a replacement for the validated policy: separately record final a, b and workspace wire exposure, readout properties, depth and native gate mix; use these to retain multiple plausible candidates, not to assert a causal error model. Use historical results to motivate hypotheses, not fit a general predictor on five distinct in-place cores.
3. Before another full 90,750-shot job, consider a small controlled calibration diagnostic for state preparation/readout and a separate staged arithmetic component or shorter compute/uncompute workload. This would test hypotheses about error accumulation without rerunning the identical full comparison. Use new hardware only after explicit approval. Keep QuantumShield as workload owner and execution manager.
4. Judge a candidate on contemporaneous comparison of joint success, and confirm it with independent replication before changing the production preference. The current joint success below 1% across all full-adder candidates calls for investigating circuit-level error accumulation as well as layout selection.

## Reproducibility

Run with NumPy: `python audit_balanced.py PATH_TO_ORIGINAL_ARCHIVES NEW_OUTPUT_DIRECTORY`. All four source archives are identified by SHA-256 in the script and AUDIT_RESULTS.json; source payloads are not duplicated here. The package includes per-input, per-bit, role, physical edge, conditional, Hamming-distance and pairwise error analyses. This is a derived research file only; Windows installation, QSmartSelect standards, GitHub and the live dashboard have not been modified.
