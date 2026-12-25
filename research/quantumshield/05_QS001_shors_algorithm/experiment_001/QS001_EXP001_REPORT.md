# QS-001 – Experiment 001
## Shor's Algorithm: Factoring 15

### Objective
Demonstrate quantum order-finding using a reduced mathematical example.

### Configuration
- Modulus: 15
- Base: 2
- Counting qubits: 4
- Work qubits: 4
- Simulated measurements: 4096
- Simulator: Qiskit Statevector
- Random seed: 2026

### Results
- Recovered factors: 3 and 5
- Candidate orders: 4 and 8
- Factorisation: Successful
- Hardware execution: No

### Interpretation
The experiment successfully demonstrates the principle of quantum order-finding on a small integer.

The true multiplicative order of 2 modulo 15 is 4. The recovered candidate 8 is also a multiple of the true order and satisfies the modular exponentiation condition.

### Limitations
This was an ideal statevector simulation.

It does not demonstrate:
- Breaking Ethereum ECDSA.
- Breaking Solana Ed25519.
- Recovering a production wallet secret.
- Running Shor's algorithm on IBM quantum hardware.

Further hardware experiments and reduced elliptic-curve discrete-log demonstrations are required.

### Reproducibility
The Python source, simulator results and SHA-256 fingerprints are included in this experiment archive.

### Conclusion
QS-001 EXP-001 successfully demonstrates the mathematical principle underlying Shor's order-finding algorithm.

