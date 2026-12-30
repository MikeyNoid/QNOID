# QNOID — SABRE routing / physical edge audit

Date: 30 December 2026. Read-only analysis; no hardware jobs, no existing software changes.

## Verified evidence

Source: QNOID_SABRE_Routing_Diagnostic_20261230T202537757559Z.zip
SHA-256: c0212625697ca6c898b2488790fc03a5ddb91e19bde7fd0a07bd8612c6ca9cd6

ZIP CRC and inventory verified; 8/8 manifest file hashes match. In WIDTH_02_ROUTES.json, WIDTH_05_ROUTES.json, WIDTH_07_ROUTES.json and WIDTH_11_ROUTES.json, all 31 routing records were recounted directly from routed operations. SWAP count, edge use, CZ-error exposure proxy, and SDK final logical maps match independent reconstruction. Reconstructed per-logical-wire gate sequences agree across all routes at each width. This cross-route comparison is not an independent logical QPY equivalence simulation.

## Lookahead vs Decay

All nine same-ordered-initial-layout pair comparisons have exactly matching ordered routed gate sequences, SWAP edge usage, active qubits, final logical map and exposure proxy. There is no observed benefit from retaining both versions as separate candidates under these tested settings. This does not establish universal equivalence across other circuits, seeds or targets.

| Logical width | Fixed-layout groups | Exact Lookahead/Decay matches | Total routes | Unique (operation sequence, initial map, final map) |
|---|---:|---:|---:|---:|
| 2 | 2 | 2 | 7 | 2 |
| 5 | 2 | 2 | 7 | 4 |
| 7 | 3 | 3 | 10 | 6 |
| 11 | 2 | 2 | 7 | 4 |
| Total | 9 | 9 | 31 | 16 |

Exact duplicates, 15/31 (48.39%), can be identified before costly validation; observed routing trials have already run and this is not a claimed transpilation-time reduction.

## Archive-selected region versus new bounded joint SABRE

The archived QSmartSelect initial map with Decay is compared with the freshly generated joint SabreLayout result. Each uses the original synthetic logical circuit, prior to full compiler initial rewriting.

| Width | Archived SWAPs | New SWAPs | Archived SWAP-edge CZ-error exposure | New exposure | Reduction |
|---|---:|---:|---:|---:|---:|
| 2 | 0 | 0 | 0 | 0 | n/a |
| 5 | 17 | 17 | 0.0324134951 | 0.0532704195 | 39.15% |
| 7 | 36 | 36 | 0.0725588081 | 0.1275553337 | 43.12% |
| 11 | 35 | 68 | 0.0841964853 | 0.1819885348 | 53.74% |

At width 11, active physical qubits are 12 vs 15, routed depth 122 vs 147. These metrics establish that equal SWAP counts do not establish equal exposure to calibrated physical edges. The exposure proxy uses one archived CZ gate error per SWAP edge; it is neither the synthesized native SWAP error nor predicted or observed fidelity. Results concern the chosen synthetic workload family and bounded search (seed 7); the newly generated layout is not the full IBM automatic preset, which has a different pipeline and search effort.

## Recommendation, not a software release

Retain Decay as the default, retain Lookahead as an optional alternative rather than unconditionally running both. Deduplicate routed candidates by native/operation sequence and full initial/final logical mappings before costly validation. Preserve the full automatic search as an option; when reusing a saved layout, check workload and target compatibility. Do not promote a new scoring rule solely on these routing-only results. The next focused research question is whether existing measured data support calibration-aware ranking factors beyond gate count and simple error sums. No further SABRE re-runs are justified on this particular synthetic workload family.
