# QS-002 EXP-006B – Arbitrary-Prime Modular Addition

## Objective

Extend reversible modular arithmetic beyond powers of two.

## Implementation

A controlled lookup XOR oracle:

|a>|b>|y> -> |a>|b>|y XOR ((a+b) mod p)>

The input registers are preserved.
The output register must be initialised to zero
to obtain the modular sum directly.

The oracle is self-inverse because it uses XOR.

## Prime fields

- p = 17
- p = 127

## Validation

All valid arithmetic input pairs were exhaustively
checked classically.

The p=17 oracle was additionally tested with ideal
Qiskit statevector simulation, including inverse
execution and restoration of the output register.

Both QPY circuits were saved and reloaded.

## Limitations

This is a reversible controlled lookup implementation.
Its circuit size grows approximately quadratically
with the modulus, with additional output-bit controls.

It is not an efficient scalable modular arithmetic
implementation.

No IBM hardware execution was performed.

## Next stage

Develop a more efficient reversible arbitrary-prime
adder using comparison, conditional subtraction,
and ancilla uncomputation.
