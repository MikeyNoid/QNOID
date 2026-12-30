# QNOID — Five-qubit SWAP-edge exposure hardware pilot audit

Date: 30 December 2026. Read-only analysis; no new hardware jobs and no production software changes.

## Evidence verification

Source: QNOID_SWAP_Exposure_Pilot_results-20261230T203852279115Z.zip
SHA-256: af7f145db2e34177920939102979e27929e1232e66894b3a44886e28c202591e
Job: dcqmnd60csbc73fihf4g, reported DONE.

Verified archive CRC, exact inventory and all 7/7 manifest hashes. Plan, submission-intent, job, QPY, calibration, runner hashes and job ID cross-bind. This audit verifies the supplied archive and independently recounts its stored raw measurements; it does not independently retrieve IBM results or rerun the QPY SDK. All 8 PUBs have 500 shots; counts and exact-word successes match the raw bitstrings.

## Hardware outcomes

Matched five-qubit generic native mirror: 156 CZ, 246 RX, 252 RZ, 102 SX before preparation/readout, depth 368. Arms use matching native gate sequences under physical relabelling as recorded by the validated runner.

| Input | Unscored joint layout | Exposure-selected layout | Selected minus unscored (pp) |
|---|---:|---:|---:|
| 00000 | 241/500 (48.2%) | 146/500 (29.2%) | -19.0 |
| 11111 | 215/500 (43.0%) | 123/500 (24.6%) | -18.4 |
| 01010 | 196/500 (39.2%) | 131/500 (26.2%) | -13.0 |
| 10101 | 186/500 (37.2%) | 136/500 (27.2%) | -10.0 |
| Total | 838/2000 (41.9%) | 536/2000 (26.8%) | -15.1 |

Descriptive Wilson 95% intervals: unscored 39.76–44.08%, selected 24.90–28.78%. These are shot-level descriptive intervals, not estimates of day-to-day or backend-to-backend variability.

## Physical output bit analysis

Bit indices are classical little-endian c0 through c4, corresponding to the plan's initial map because the mirror returns to the input positions. Each expected bit value is balanced across four patterns, 1000 shots per value.

| Logical bit | Unscored physical qubit | Unscored readout calibration | Unscored measured bit mismatch | Selected physical qubit | Selected readout calibration | Selected measured bit mismatch |
|---|---:|---:|---:|---:|---:|---:|
| 0 | 77 | 7.1899% | 487/2000 (24.35%) | 98 | 0.5371% | 550/2000 (27.50%) |
| 1 | 85 | 0.5615% | 546/2000 (27.30%) | 111 | 0.9521% | 792/2000 (39.60%) |
| 2 | 84 | 0.6348% | 565/2000 (28.25%) | 110 | 0.5493% | 770/2000 (38.50%) |
| 3 | 86 | 0.3906% | 600/2000 (30.00%) | 112 | 0.7568% | 781/2000 (39.05%) |
| 4 | 87 | 4.6753% | 555/2000 (27.75%) | 113 | 18.4692% | 797/2000 (39.85%) |

The selected layout contains a conspicuously high calibrated measurement-error endpoint (113). It is a candidate warning indicator, not an established cause. Three other low-readout-error physical qubits have substantially higher measured bit mismatch than the controls. Excluding classical bit 4, correct four-bit output: unscored 909/2000 (45.45%), selected 620/2000 (31.00%), difference -14.45 pp. This is a post hoc descriptive exclusion, not an error-mitigation procedure or new hardware experiment. Mean measured bit mismatch over all five bits: 27.53% vs 36.90%. Shots with two or more incorrect bits: 901/2000 (45.05%) vs 1199/2000 (59.95%). Errors are not adequately described by a single readout endpoint.

## Interpretation and recommendation

The archived SWAP-edge proxy (0.0532704 vs 0.0324135) and native gate-error sum proxy (0.579002 vs 0.374792) both favor the selected region; the observed mirror return rates do not. Mean measurement-error calibration favors the unscored region (2.6904% vs 4.2529%). A joint region-level pilot does not establish an independent causal relationship between any one calibration metric and success.

Retain SWAP edge exposure as a diagnostic, not a primary ranking rule. Flag exceptionally noisy measured endpoints explicitly, rather than burying them in a mean. The next scoring study should use held-out measured outcomes, capture actual per-qubit readout properties, circuit exposure by gate/edge, coherence (T1/T2) and circuit duration/scheduling when available, and avoid training or promoting a scoring rule on a single pilot. Detailed coherence properties and pulse/scheduled duration were not included in the supplied submission calibration; one cannot infer them from the proxy. Continue with the standard already preserved until a new candidate policy has independent hardware validation. No additional hardware job is needed to establish the current finding.
