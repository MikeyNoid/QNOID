# QS-001 EXP-002
## IBM Fez Hardware Analysis

### Execution
- Backend: ibm_fez
- Job ID: dcnb4v1kg2os73eqjrkg
- Shots: 4096
- Modulus: 15
- Base: 2

### Mathematical result
- Actual multiplicative order: 4
- Hardware-recovered factors: [3, 5]
- Factorisation successful: True

### Hardware measurements
- Shots supporting successful factor recovery: 2399
- Percentage supporting factor recovery: 58.5693%
- Measurements at ideal phase peaks: 2399
- Hardware peak percentage: 58.5693%

### Simulator comparison
- Simulator measurements at ideal phase peaks: 2405
- Simulator peak percentage: 58.7158%

### Interpretation
The analysis uses continued fractions to estimate phase denominators.
Multiples of those denominators are tested against modular exponentiation.
The smallest valid order is used for classical factor recovery.

The hardware results are noisy and need to be interpreted as a
small-scale demonstration, not as a production cryptographic attack.

### Limitations
- Reduced modulus N=15.
- Small educational example.
- IBM hardware noise affects measurement frequencies.
- No production blockchain keys or signatures were attacked.
