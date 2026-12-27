# QNOID Experiment 012 — Five-Replication Scientific Report

## Experimental design

- Backend: IBM Fez
- Independent hardware replications: 5
- Circuits per replication: 45
- Shots per circuit: 1,000
- Total measurements: 225,000

## Average group fidelity

| Group | Mean fidelity |
|---|---:|
| best | 94.51500% |
| native | 94.63500% |
| default | 89.73500% |
| random_controls | 88.79800% |
| worst | 16.99000% |

## Individual replication comparisons

| Replication | Best vs default | Best vs native | Best vs random | Best vs worst |
|---|---|---|---|---|
| R1 | Not significant | Not significant | Not significant | Significant |
| R2 | Not significant | Not significant | Significant | Significant |
| R3 | Not significant | Not significant | Not significant | Significant |
| R4 | Not significant | Not significant | Not significant | Significant |
| R5 | Not significant | Not significant | Not significant | Significant |

## Statistical interpretation

- Best versus worst was statistically significant in all five replications.
- Best versus default was not statistically significant in any replication.
- Best versus native was not statistically significant in any replication.
- Best versus the random-control mean was significant in one of five replications.
- The results do not establish that SmartSelect's best selection consistently outperforms native or default selection.

## Replication job records

| Run | IBM job ID | Backend | Shots |
|---|---|---|---:|
| R1 | dcmqupsf4m3s73cjm5r0 | ibm_fez | 45,000 |
| R2 | dcn52gm3bgfs73dudbg0 | ibm_fez | 45,000 |
| R3 | dcn8mtm3bgfs73duirig | ibm_fez | 45,000 |
| R4 | dcn8vem3bgfs73duj840 | ibm_fez | 45,000 |
| R5 | dcn93ne3bgfs73dujdvg | ibm_fez | 45,000 |

## Methodological limitations

The five runs are treated as separate replications. The reported group averages are descriptive.
Individual comparison confidence intervals are retained in FIVE_RUN_COMPARISON.json.
No pooled statistical significance claim is made.
The evidence establishes observed hardware measurement outcomes, not universal performance across quantum processors.

## Evidence integrity

Original RESULTS.json SHA-256 fingerprints are included in the machine-readable comparison file.
The original hardware evidence is preserved separately in the R1-R5 directories.
