# QS-002 EXP-005 – Framework Foundation

Three configurations validated: order-11, order-53 and secp256k1.

The order-11 reversible lookup oracle and Qiskit circuit are built.
Lookup restrictions are enforced for larger curves.

The lookup oracle uses a classical precomputed table and is not
a scalable reversible arithmetic implementation.

The configured generator is checked against the curve equation,
and the configured order is checked by scalar multiplication.
This does not independently prove exact order for arbitrary curves.

No hardware execution or production cryptographic attack occurred.

Next stage: scalable reversible elliptic-curve arithmetic.
