# QNOID QSmartSelect — 11-qubit SWAP-edge exposure audit
**Date:** 30 December 2026 (UK)  
**Backend:** IBM Fez (Heron); job dcqmunu0csbc73fihvl0  
**Status:** Evidence integrity independently verified; production adoption not recommended on this evidence.

## Evidence and methods
- Source results archive: QNOID_SWAP_Exposure_11Q_results-20261230T205836006878Z.zip
- SHA-256: `16105df26232d12ddf18f940d9bc11a1a383c36385ca54cdb656ac82ac8389e5`
- ZIP CRC/inventory and 10 listed file fingerprints passed; plan-to-intent, job-to-intent, results-to-job and results-to-plan hash bindings, runner hash and all five plan payload fingerprints independently matched. All 32 PUB order records, raw bitstrings, recorded counts and aggregate joint, logical, routing-wire and per-wire errors independently recounted (16,000 shots). Candidate selection reproduced using 72 eligible embedding records, 136 eligible same-set pairs and the prespecified ranking. No additional hardware jobs, changes to the archived circuit or standard software.
- Actual validation on user's SDK: 8 basis-state and 3 complex state probes passed (not full operator proof). Both mappings used an identical 12-wire native mirror under physical relabelling; 11 data bits + one routing wire. 4,000 shots per mapping for the mirror and 4,000 for a preparation/readout (SPAM) reference. Same 12 physical qubits in both arms, same routing wire (physical 145), ID 125 unchanged at logical wire 0. All other logical wire roles change. Native mirror contains 576 RZ, 420 SX, 324 RX, 336 CZ. Routed forward 35 SWAPs, depth 122; native forward depth 486, mirror depth 972. 210 CZ from SWAP segments (62.5%), 126 from other segments.
- Metadata recovery: 1,048 operation records, 143/144 qubits with accepted T1/T2, one missing T2, all 144 missing frequency. Frequency was descriptive only and not used in ranking. All selected qubits have valid T1/T2 and required used-gate calibration; no missing selected requirements. 432/504 embeddings did not meet readout or native two-qubit error cap. Selection retained all earlier numeric limits.

## Actual mapping and calibration
Higher: [125,126,127,137,147,146,144,143,136,123,124,145]  
Lower: [125,124,123,136,143,144,146,147,137,127,126,145]

| Metric | Higher | Lower | Interpretation |
|---|---:|---:|---|
| Forward one-CZ-per-SWAP proxy | 0.1141556851 | 0.1007913866 | 11.707% lower |
| Native SWAP-origin error sum | 0.8271015346 | 0.7335528034 | 11.310% lower |
| Non-SWAP native error sum | 0.4924300544 | 0.4848066539 | 1.548% lower |
| All native error sum | 1.3195315890 | 1.2183594573 | 7.667% lower |
| Two-qubit error sum | 1.0722540523 | 0.9867014282 | 7.979% lower |
| One-qubit error sum | 0.2472775367 | 0.2316580291 | 6.316% lower |
| Mean logical readout error | 1.224032% | 1.224032% | identical |
| Mean physical readout error | 1.303101% | 1.303101% | identical |
| Routing-wire readout calibration | 2.172852% | 2.172852% | identical, q145 |
| Max readout error | 5.078125% | 5.078125% | identical, q126 |
| Max used native 2q error | 0.754604% | 0.754604% | identical |
| Critical path duration proxy | 32.800 μs | 32.744 μs | 0.171% lower |
| Idle/T1 sum proxy | 2.330830 | 2.327485 | 0.144% lower |
| Idle/T2 sum proxy | 3.398716 | 3.406227 | 0.221% higher |

Error sums are dimensionless calibration proxies, not measured probabilities. Duration is modelled from instruction durations, not a measured pulse schedule; idle estimates and role-dependent noise remain confounders. The 12 qubits have identical physical population, not identical logical placement. Frequency unavailable.

The routing wire's adjacent CZ error-weighted exposure **increases** from 0.134015 to 0.137491 (~2.59%) under the lower total-exposure mapping (q144–145 uses 30→34 and q145–146 uses 34→30). Routing-wire improvement consequently cannot be explained simply by lower direct calibrated adjacent gate exposure. No causal attribution is warranted.

## Hardware results (independent recount)
| Metric | Higher | Lower | Lower minus higher |
|---|---:|---:|---:|
| Mirror joint return | 3/4000 = 0.075% | 2/4000 = 0.050% | −0.025 pp |
| Mirror logical return (11 bits) | 4/4000 = 0.100% | 2/4000 = 0.050% | −0.050 pp |
| Routing wire zero | 3168/4000 = 79.200% | 3546/4000 = 88.650% | +9.450 pp |
| Logical bit error mean | 49.1932% | 49.6386% | +0.4455 pp (worse) |
| Logical mean Hamming distance | 5.41125 | 5.46025 | +0.04900 (worse) |
| All-wire mean Hamming distance | 5.61925 | 5.57375 | −0.04550 |
| SPAM joint return | 3417/4000 = 85.425% | 3451/4000 = 86.275% | +0.850 pp |
| SPAM logical return | 3441/4000 = 86.025% | 3473/4000 = 86.825% | +0.800 pp |
| SPAM routing zero | 3975/4000 = 99.375% | 3977/4000 = 99.425% | +0.050 pp |

Descriptive shot-level Newcombe difference intervals: joint mirror [−0.17475,+0.11610] pp; routing-wire zero [+7.8523,+11.0462] pp; reference joint [−0.67817,+2.37824] pp. Intervals assume shots as observations and do not account for correlated error, within-job drift, or independent experiment replication.

Routing-wire zero increased for every input: 0 +10.8 pp, 2047 +8.6, 682 +5.4, 1365 +12.6, 819 +10.0, 1228 +9.0, 240 +9.2, 1807 +10.0. The all-wire Hamming improvement arises from the routing wire, not from the data bits. The latter have near 50% error on average, consistent with a near-random data-return noise floor in this deep mirror, though not proof that the full distribution is uniform.

## Implication for QSmartSelect
The lower proxy matched the intended calibration contrast and made routing-wire zero more frequent in this single controlled job. It did not increase measured joint return, and a single job cannot establish a width-specific effect or an independent SWAP error mechanism. Previously, the 5-logical-qubit pilot (different physical regions; 156 CZ, depth 368, 2,000 shots per mapping) returned 41.9% vs 26.8%, despite 39.15% lower SWAP-edge proxy. Cross-width comparisons are not equal-resource comparisons. Neither pilot supports promoting calibrated SWAP-edge exposure as a production ranking criterion. Preserve it as a research diagnostic, alongside role-specific error/cleanliness and all current calibration metrics. Keep QSmartSelect v2.0.0 and previous scientific NFT fingerprints unchanged.

Suggested next research, if approved: a generic matched shallow-to-deep mirror depth sweep at fixed 11 logical qubits, calibrated against actual measured success away from the present near-random floor, with same qubit set and independent replicates. No immediate further QPU use or software change recommended. Reduce excessive depth of diagnostic circuits before testing ranking effects; distinguish controlled layout experiments from complete selection policy validation.
