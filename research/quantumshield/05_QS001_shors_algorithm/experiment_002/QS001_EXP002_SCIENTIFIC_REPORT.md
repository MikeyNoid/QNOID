# QS-001 – Experiment 002
## Optimised Shor Modular Arithmetic

### Objective
Reduce the resource requirements of the Shor order-finding demonstration for N=15.

### Mathematical approach
For base a=2 and modulus N=15:

2^0 mod 15 = 1
2^1 mod 15 = 2
2^2 mod 15 = 4
2^3 mod 15 = 8
2^4 mod 15 = 1

The four-state modular multiplication orbit can therefore be represented using two work qubits.

The implementation replaces generic matrix-based modular multiplication with controlled reversible arithmetic operations.

### Simulator results
- Logical qubits: 6
- Circuit depth: 11
- Circuit gates: 19
- Simulated measurements: 4096
- Arithmetic validation: 16/16 passed
- Recovered factors: 3 and 5
- Candidate orders: 4 and 8

### IBM Fez compilation
- Backend: ibm_fez
- Best optimisation level: 2
- Transpiler seed: 0
- Physical circuit width: 156
- Compiled depth: 99
- Total gates: 133
- Two-qubit gates: 28

### Comparison
Previous best compilation:
- 664 two-qubit gates
- Depth 2594

Optimised compilation:
- 28 two-qubit gates
- Depth 99

Reduction in two-qubit gates: approximately 95.8%.

### Scientific limitations
This is a reduced N=15 demonstration, not a general-purpose modular multiplier.

The simulator results are ideal noiseless results. IBM Fez compilation is not evidence of successful quantum hardware execution.

No production Ethereum, Solana or Parano1d cryptographic keys have been attacked.

### Conclusion
The specialised modular arithmetic implementation substantially reduces the compiled circuit resource requirements.

The next stage is physical execution on IBM Fez and comparison against the ideal simulator.

