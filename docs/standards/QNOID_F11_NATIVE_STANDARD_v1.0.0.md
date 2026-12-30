# QNOID F11 native candidate standard v1.0.0

2026-12-30. Additive, versioned software; the original arithmetic and old strict hardware handover are unchanged. The two successful 053A/053B adapters are included byte-for-byte because they are not on main at the checked paths. The original 115-gate arithmetic remains the reference. The F11 catalogue adds copy and in-place candidates, uses the same six SDK cancellation iterations, and does not replace preserved QPY. The native selection policy accepts IBM automatic and QSmartSelect recommendations as separate candidate sources. QuantumShield checks the native valid subspace and evidence binding; QSmartSelect ranks accepted complete-calibration implementations. A compile-only handover contains both layout permutations, active physical qubits, workload/compiled hashes and calibration/evidence hashes. Extra routing qubits in IBM automatic layouts are retained. No execution authorization.

## Reported local Qiskit 2.6.3 results

| Circuit | Logical gates | Logical qubits | IBM auto entanglers/depth | QSmartSelect entanglers/depth |
| --- | ---: | ---: | --- | --- |
| Original | 79 | 12 | 616 / 1360 | 736 / 1454 |
| Copy | 86 | 16 | 604 / 1219 | no eligible layout |
| In-place | 76 | 11 | 634 / 1442 | 728 / 1416 |

Full native valid-domain and common relative-phase checks passed (121 basis cases and three coherent probes each) for original IBM auto, in-place IBM auto, and in-place QSmartSelect. The remaining two compiled variants passed three coherent probes only; they are not eligible under the full-validation policy. Selected original IBM auto uses 13 compact physical qubits, including a routing qubit. Lowest complete error-sum proxy among eligible candidates: 1.5383382341042338; it is not a hardware outcome or proof of optimality.

Preserved compilation evidence SHA-256: 7daa64eff315b5a75ac8fe5b57922b090576427abddfb20f90af92e4640498bf.
Preserved validation evidence SHA-256: 8e85838460ab9366ea6af19c466335642c0defc64c3cef98ddba48e46535007a.
Selected QPY SHA-256: ab43f417b40094cdaa03cfae20002e61f40110d48559315ef1bb99f5c7c45af1.

The local evidence is reported by the owner; the installer independently verifies both exact archives and reproduces their compile-only policy decision before staging source bytes. Prior anchored releases are unaffected. Publication on public main and integration into a future approved execution plan are separate steps.
