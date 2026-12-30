# QSmartSelect native routing standard v2.0.0

Status: standard for new Heron-native integrations; compilation-only evidence, hardware accuracy pending. 30 December 2026.

## Standard workflow

1. QuantumShield creates an immutable QPY mathematical workload and requirements.
2. QSmartSelect compiles the same QPY using IBM's automatic placement and calibration-selected placement; seeds 7, 13, 23, 41, 67 and 97, fractional CZ/RZZ/RX target and existing optimisation level 3. Seed 7 is a reproducible automatic reference. Two fixed regions (automatic and calibration-selected) and up to two weighted-distance variants per region are included, with at most 22 compilation trials. This generalises the preserved 19-candidate search; it is not a rerun of that search.
3. Candidates must be supported by the same target, preserve ordered initial/final mappings, fit the requested compact validation budget and have complete calibrated error coverage. Rank by native entangler count, calibrated error-sum proxy and depth, in that order. This ordering is explicit for the current routing improvement objective; it does not guarantee lower values on all axes or higher physical accuracy. Report comparisons with the automatic seed-7 incumbent.
4. QuantumShield supplies a workload-specific complete native semantic validator. The first two distinct eligible QPY candidates are eligible for full validation; partial basis/probe-only checks are never sufficient. Failed candidates are rejected, and no recommendation is returned if no candidate passes. The validator must verify the entire intended valid subspace and relative phases, including workspace, with actual layout permutations. No mathematical implementation is defined inside QSmartSelect.
5. The v2 workflow hands back exact compiled QPY bytes, both layouts, scores and bound fingerprints; the QuantumShield caller must preserve the returned report, QPY bytes and validation record and independently authorise any subsequent execution plan. Never recompile the winner for execution.

As with the existing bridge, include both the repository root and its `research/` directory on Python’s import path. New integrations call `research.quantumshield.software.QS002.ecdlp_framework.integration.qsmartselect_workflow_v2.optimise` with the existing v1 workload request and a trusted native validator. The QSmartSelect standard entry point is `research.qsmartselect.integration.workload_selection_v2.select_workload`. The prior v1 APIs and evidence remain unchanged for historical reproducibility. The strategy does not require a second SmartSelect implementation or introduce hardware job submission.

## F11 in-place target and reported results

Same validated 76 logical gates, 11 logical qubits, modular addition over F11. All values from the reported 19-candidate routing run, observed calibration unchanged.

| Metric | IBM automatic in-place (incumbent) | Earlier QSmartSelect in-place | New best (automatic seed 41) |
|---|---:|---:|---:|
| Native entanglers | 634 | 728 | 584 |
| Native depth | 1442 | 1416 | 1347 |
| Calibrated gate-error sum (proxy) | 1.562813 | 1.881029 | 1.431742 |
| Full clean basis tests | 121/121 | 121/121 | 121/121 |

The 584-entangler candidate came from the IBM automatic compiler via QSmartSelect's seed search, not a distinct proprietary routing algorithm. It improves the prior IBM in-place compilation by 7.89% in entanglers, 6.59% in depth and 8.39% in the error-sum proxy. It does **not** establish device accuracy improvement. The prior IBM automatic in-place hardware arm scored 149/30,250 joint successes (0.493%). The candidate has not been physically executed. A future paired comparison should use the exact preserved incumbent and candidate under matching calibration/shot conditions; the earlier physical result is context, not a substitute for a contemporaneous control.

Evidence path (local, preserved): `development_archive/integration/F11_ROUTING_SEARCH/QNOID_F11_Routing_Search_20261230T183206870302Z.zip`
SHA-256: `87e10fba5bf2702681bf82127a14a3e111fffb2732a466b5907ff35c488336ce`.

The acceptance module checks the exact local ZIP, its internal fingerprints, original 76-gate QPY, validation records, layout inventory and chosen QPY, without compilation or hardware. That local archive has not been independently transferred to GitHub as part of the standard release; the installation checks it on the owner's machine. The new general-purpose policy has offline fixture coverage; actual SDK integration of the new entry point requires the established local environment. No change to existing NFT, dashboard, arithmetic, or old evidence files.

## Local installation

Extract the versioned ZIP and run its `scripts/install_qsmartselect_routing_v2.py` with the existing QNOID `.venv` Python. It checks the exact routing archive, copies its verified legacy dependencies, verifies all new source bytes, runs the offline policy tests and stages the selected QPY plus a compile-only handover under `development_archive/standard_software/QSmartSelect-Routing-v2.0.0`. No API key, recompilation or hardware execution. It refuses to overwrite a prior installation. GitHub publication requires separate approval.
