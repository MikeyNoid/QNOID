# QS-002 EXP-006C – Reversible Ripple-Carry Arithmetic

## Objective
Establish a reusable gate-level quantum arithmetic primitive.

## Implementation
Qiskit CDKMRippleCarryAdder, fixed-width configuration.

Operation:
|a>|b> -> |a>|a+b mod 2^n>

The auxiliary workspace is restored to zero.

## Validation
- 256 exhaustive four-bit addition tests.
- 256 inverse-operation tests.
- Workspace restoration verified.
- Ideal statevector simulation.
- Transpilation to U and CX basis gates.
- Forward and inverse QPY circuits preserved.

## Measured baseline
- 9 logical qubits.
- 127 transpiled gates.
- Circuit depth 94.
- 64 CX gates.
- 63 U gates.

## Limitations
This implementation performs addition modulo 2^n.
It does not yet implement arbitrary-prime modular reduction.
No IBM hardware execution was performed.

## Next stage
Reversible conditional subtraction and arbitrary-prime
modular arithmetic.
