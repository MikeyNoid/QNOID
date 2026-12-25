# QNOID - Experiment 012-R1 Replication Report

## Experimental scope

- Software: SmartSelect v0.4.0.
- Backend: IBM Fez.
- Execution date: 24 December 2026 UTC.
- External replication identifier: 012-R1.
- Internal experiment identifier: 012.
- Protocol: three-qubit GHZ fidelity estimation.
- Nine comparison groups and five measurement settings.
- 45 circuits and 1,000 shots per circuit.
- 45,000 replication measurements.
- 90,000 validated measurements across both experiments.
- Fresh calibration and independently generated circuits.
- Original experiment and replication preserved separately.

## Scientific results

| Group | Original | Replication | Change (pp) |
|---|---:|---:|---:|
| best | 95.425% | 94.100% | -1.325 |
| default | 89.750% | 89.150% | -0.600 |
| native | 94.125% | 94.350% | +0.225 |
| random01 | 92.675% | 94.750% | +2.075 |
| random02 | 90.425% | 87.275% | -3.150 |
| random03 | 78.075% | 94.300% | +16.225 |
| random04 | 91.675% | 94.450% | +2.775 |
| random05 | 89.625% | 93.075% | +3.450 |
| worst | 17.375% | 18.625% | +1.250 |
| random_mean | 88.495% | 92.770% | +4.275 |

## Replication confidence intervals

| Group | Fidelity | Lower | Upper | Entanglement criterion |
|---|---:|---:|---:|---|
| best | 94.100% | 90.484% | 96.660% | True |
| default | 89.150% | 84.590% | 92.737% | True |
| native | 94.350% | 90.787% | 96.854% | True |
| random01 | 94.750% | 91.284% | 97.149% | True |
| random02 | 87.275% | 82.423% | 91.184% | True |
| random03 | 94.300% | 90.725% | 96.816% | True |
| random04 | 94.450% | 90.925% | 96.913% | True |
| random05 | 93.075% | 89.233% | 95.880% | True |
| worst | 18.625% | 10.960% | 26.386% | False |

## Within-replication comparisons

| Comparison | Difference (pp) | Lower | Upper | Positive |
|---|---:|---:|---:|---|
| best_vs_default | +4.950 | -2.253 | +12.070 | False |
| best_vs_native | -0.250 | -6.369 | +5.874 | False |
| best_vs_random_mean | +1.330 | -5.104 | +7.742 | False |
| best_vs_worst | +75.475 | +64.098 | +85.701 | True |

## Interpretation

- SmartSelect achieved 95.425% and 94.100% fidelity.
- SmartSelect ranked first and fifth respectively.
- Eight of nine groups met the entanglement criterion in each run.
- The positive advantage over the worst group was reproduced.
- Statistical superiority over the random mean was not reproduced.
- Superiority over default and native was not established.
- Best and native selected identical physical qubits in the replication.
- Between-run changes are descriptive, not formal significance tests.
- Random group labels do not necessarily represent identical qubits across runs.
- Both favourable and unfavourable results are retained.

## Operational verification

The reported execution and verification outputs establish successful
end-to-end operation of the authenticated SmartSelect hardware pathway.

- Original project integrity: 403/403.
- Replication operational software: 84/84.
- Trusted preview evidence: 50/50.
- Scientific self-tests: 10/10.
- Raw measurements reconstructed: 45,000/45,000.
- Measurement counts and success probabilities: 45/45.
- Group fidelities, variances and intervals: 9/9.
- Comparison intervals: 4/4.
- Comparison flags: 8/8.
- Preservation archive members: 142/142.

## Engineering lesson AM11

Python isolated mode removes the normal local script import path.
The initial CLI invocation therefore failed to locate a local module.
The module existed and matched its authenticated fingerprint.
An explicit authenticated local import path resolved the issue.
No operational SmartSelect source amendment was required.
The successful replication used the corrected invocation pathway.

## Limitations

- Independent reconstruction does not authenticate physical hardware origin.
- Results do not establish universal SmartSelect superiority.
- Statistical bounds depend on the intended protocol and sampling assumptions.
- The replication reused the existing Python environment.
- Filesystem separation is not an operating-system security sandbox.
- The session metadata retains hardware_authorized=false despite explicit submission confirmation and a returned job ID; its meaning must not be overstated.
- The private preservation archive is unencrypted and stored locally.
- Encrypted off-device backup remains unverified.
- Blockchain anchoring and public release remain pending.

## Evidence fingerprints

- Original results SHA-256: `9ec52158e9556248a0cef91a0c32646a311d6bc7fe27049a7b7d3980e8f0a51f`
- Replication results SHA-256: `c09ea203d4ddbc187f4dec02edb87d8c887aee1511ed2e2a3b922d1601771198`
- Replication scientific payload SHA-256: `b8073747d9094b44d62beb3bcaabbda092be6eb1c6f9c1692c04f56840e9b5f5`
- Replication preservation archive SHA-256: `a3fabd612ae4e2f44d71136402a53f0dff0ca4b14a9baaa0eb55d3dedde89b55`

The eight-phase QNOID roadmap remains unchanged.
