# QS-002 EXP-004 – Quantum ECDLP Simulation

## Objective

Investigate Fourier-sampling relationships associated
with the elliptic-curve discrete logarithm problem.

## Curve

Equation: y² = x³ + 2x + 3 mod 127

Generator: (67,75)
Order: 53
Public key: (86,56)
Reference private key: 17

## Results

Simulator samples: 4,096

Best-ranked candidate: 17

Reference match: PASS

The simulated Fourier distribution ranked the correct
reference scalar first using mean circular residual.

## Methodology

An idealised elliptic-curve group oracle was evaluated
using classical point arithmetic.

A classical NumPy array represented the postselected
amplitude distribution.

NumPy performed a two-dimensional discrete Fourier
transform, followed by classical sampling.

Candidate scalars were enumerated classically and
ranked against the resulting measurement distribution.

## Scientific limitations

This experiment did not execute a quantum algorithm
on quantum hardware.

No reversible elliptic-curve oracle was constructed.

No quantum Fourier transform was physically executed.

No quantum speedup was demonstrated.

No production Ethereum cryptography was attacked.

The Fourier register dimensions are conceptual
simulation dimensions, not verified hardware resources.

## Interpretation

The result demonstrates a mathematical relationship
between elliptic-curve group structure and Fourier
sampling.

It is a useful development-stage model for subsequent
quantum circuit research.

It does not establish successful quantum recovery
of a private key.

## Next experiment

Develop an actual reversible quantum circuit for
a reduced elliptic-curve discrete logarithm problem.
