
# QS002 Reusable ECDLP Framework

Reusable elliptic-curve research architecture.

- core: curve parameters and point arithmetic
- oracles: lookup oracle and future reversible arithmetic interface
- quantum: QFT and circuit builder
- configs: order-11, order-53 and secp256k1 configurations

The lookup oracle is limited to small educational curves.
Larger curves require scalable reversible arithmetic.

The framework validates the configured generator and checks
that the supplied order annihilates it. It does not independently
prove the exact order for arbitrary user-supplied configurations.

No production cryptography has been attacked.
No IBM hardware execution is included in this stage.
