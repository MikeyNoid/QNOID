# QSmartSelect native synthesis — independent evidence audit
30 December 2026 | audit v1.0.0

## Verdict
PASS — archive integrity, raw measurement recount, recorded calibration/resource consistency and three-job replication. The fractional-enabled mixed KAK strategy is supported for the tested generic medium mirror benchmark (11 logical qubits plus one routing wire). Recommend introducing it as an exact-equivalence-checked candidate, retaining the existing standard and incumbent fallback. Do not claim improvement for F11 arithmetic, larger circuits, every input state on hardware, or against IBM automatic compilation without a direct comparison.

Source: QNOID_11Q_Native_Synthesis_run-20261230T213140096497Z_20261230T213750662802Z.zip
SHA-256: 1376e8c8a855268e43618545fab847bbba52657153e49bddde247ae178530b10
Local source path: C:\Users\Owner\QNOID\development_archive\integration\QSMARTSELECT_NATIVE_SYNTHESIS_11Q_v1.0.0\QNOID_11Q_Native_Synthesis_run-20261230T213140096497Z_20261230T213750662802Z.zip

Archive CRC: PASS; 27 manifest-listed payloads verified, manifest complete, no duplicate filenames. Runner hash matches the previously supplied source. All three plan/intent/job/results fingerprint chains verified. No block construction failures recorded. All 80 PUB records (500 shots each) independently recounted; individual histograms, raw counts, logical and joint return counts, per-wire errors, routing zero, Hamming distances, Wilson intervals and contrasts reproduced. Eight input patterns match each arm. Three distinct job IDs. All three archived execution calibration files identical (SHA-256 484c8e23c283720589eb40e076d3a3c8ca5c5bb54a5607d3b114867cb3a8a774). Search calibration has a separate fingerprint; used gate-error proxies agree with the execution records. Recorded native edge counts and two-qubit error sums independently reconciled against the calibration mapping. QPY files fingerprinted but not re-simulated here; archived runner records exact local unitary checks and eight basis plus three complex full-circuit probes. No independent IBM API query was made; usage, provenance and validation status are archive-reported.

## Hardware: IBM Fez, generic medium forward/inverse mirror
Same 12 physical wires for all arms: [125,126,127,137,147,146,144,143,136,123,124,145]. Last wire routing ancilla. Exact complete tested prefix (not the full deep workload). Candidate construction optimised forward and inverse separately. 30 blocks. Fractional-enabled mixed choice: 17 original blocks, 7 fractional KAK, 6 CZ KAK. CZ-only candidate: 20 original, 10 CZ KAK. All results are observed outcomes, not theoretical fidelity.

| Job | Original | Fractional-enabled | Gain | Descriptive contrast interval (pp) |
|---|---:|---:|---:|---:|
| dcqngim0csbc73fij0a0 | 387/4000 (9.675%) | 875/4000 (21.875%) | +12.200 pp | [10.397,14.001] |
| dcqni70q40ec73fugp6g | 370/4000 (9.250%) | 855/4000 (21.375%) | +12.125 pp | [10.568,13.681] |
| dcqnisoq40ec73fugqmg | 334/4000 (8.350%) | 729/4000 (18.225%) | +9.875 pp | [8.404,11.349] |
| pooled descriptive | 1091/12000 (9.092%) | 2459/12000 (20.492%) | +11.400 pp | not pooled as independent replications |

Screen additionally included CZ-only (514/4000; 12.85%). Three jobs explicitly met preregistered threshold (>=5 pp, positive contrast interval and positive logical gain). Screen intervals adjusted for two comparisons; confirmation intervals descriptive. All jobs were on the same backend/time window, not separate devices or calibration epochs.

| Pooled metric | Original | Fractional-enabled |
|---|---:|---:|
| Joint return | 9.092% | 20.492% |
| Logical return | 9.333% | 21.450% |
| Routing wire clean | 94.017% | 92.625% |
| Mean Hamming distance | 3.0795 | 2.1079 |
| Joint relative improvement | baseline | 125.39% (2.254x) |

24,000 matched original/fractional measurements; 4,000 additional CZ-only measurements; 12,000 SPAM reference measurements. Total 40,000. SPAM reference joint 10122/12000 = 84.35%. No correction of raw results by reference.

## Native compiled resources (mirror only; same map)
| Metric | Original | CZ KAK | Fractional-enabled |
|---|---:|---:|---:|
| Native entanglers | 108 | 72 | 72 |
| CZ | 108 | 72 | 46 |
| RZZ | 0 | 0 | 26 |
| Circuit depth | 328 | 264 | 314 |
| Total gate-error sum proxy | 0.427626 | 0.284764 | 0.263461 |
| Two-qubit error sum proxy | 0.341399 | 0.221467 | 0.195039 |
| Duration proxy (microseconds) | 10.752 | 7.360 | 7.432 |
| Max two-qubit error | 0.007546 | 0.007546 | 0.005492 |
| Idle/T1 sum proxy | 0.765487 | 0.520266 | 0.525007 |
| Idle/T2 sum proxy | 1.113505 | 0.747751 | 0.754295 |
| Total operations | 560 | 477 | 565 |

Fractional-enabled vs original: -33.33% native entanglers, -4.27% depth, -38.39% total error proxy, -42.87% two-qubit error proxy, -30.88% duration proxy. Total operations do not all decrease; virtual RZ operations increase. CZ KAK has lower depth and duration proxy, but much lower measured joint return in the screen. Error sums and duration are estimates from archived calibration, not measured fidelities or actual scheduled durations. Frequency diagnostics missing on the archived 12 qubits, but all used operations have error/duration coverage. T1/T2 and readout present. Routing-wire cleanliness drops 1.392 pp, an important trade-off.

## Resource ledger
Prior depth sweep 0.108153 RUs; native synthesis screen 0.106713, confirmations 0.088719 each; new 0.284151; campaign total 0.392304 of authorised 3.000000 RUs; arithmetic remainder 2.607696 RUs. All three native jobs completed; no additional job was submitted for this audit.

## Recommended next step (not yet installed)
Preserve original study archive unchanged. Introduce exact local native synthesis as a reusable optional QSmartSelect candidate, not a global replacement. Keep incumbent, CZ-only and fractional-enabled candidates. Reject missing calibration, unsupported gates/angles, changed mapping or non-equivalence; require end-to-end semantic validation and calibrated resource comparisons for each distinct workload. Test on representative generic workloads across widths/depths and compare with the incumbent and automatic compilation using matched maps and complete circuits. Keep hardware execution under explicit approval and preserve negative findings. Promote only after regression testing. Existing NFT commitments and production standards are unchanged.

## Reproduce this offline audit
Python 3.10+ standard library only; from the audit working directory containing a native_synthesis_audit subfolder, use:
python native_synthesis_audit/audit.py path/to/original-evidence.zip

AUDIT_RESULTS.json contains exact recounted metrics and archived resource fields. The script does not run, import, or modify the archived experiment. Original user evidence remains separate to avoid duplicating payloads.
