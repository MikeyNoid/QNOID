# QS-002 EXP-001 – Ethereum Quantum Security Baseline

## 1. Research objective

Establish how Ethereum's conventional externally owned accounts
use elliptic-curve cryptography and investigate the theoretical
quantum threat posed by Shor's algorithm.

## 2. Ethereum signature architecture

Ordinary externally owned Ethereum accounts use:

- Digital signature: ECDSA
- Elliptic curve: secp256k1
- Private key: a secret scalar
- Public key: private key multiplied by the curve generator
- Address derivation: Keccak-256 hashing of the public key

The public key can be recovered from a valid transaction signature.

Smart contract accounts may use alternative authentication
and verification mechanisms and are outside this initial scope.

## 3. Mathematical foundation

The public key is calculated as:

Q = dG

Where:

- Q = public key
- d = private key
- G = elliptic-curve generator point

The security assumption is that deriving d from Q is
computationally infeasible using conventional computers
at production key sizes.

This is the elliptic-curve discrete logarithm problem.

## 4. Quantum vulnerability

Shor's algorithm can theoretically solve the elliptic-curve
discrete logarithm problem efficiently on a sufficiently
powerful, fault-tolerant quantum computer.

If the public key is available, a successful solution
could reveal the corresponding private key.

This would undermine the security of conventional
ECDSA-based Ethereum account signatures.

## 5. Important distinction

An Ethereum address is a hash-derived identifier,
not the public key itself.

A conventional Ethereum transaction signature allows
the signer's public key to be recovered.

Therefore, the exposure of an account depends partly
on whether its public key has been revealed.

This research does not claim that current quantum
processors can attack production Ethereum keys.

## 6. Research questions

1. How does Ethereum generate and verify ECDSA signatures?
2. How does Shor's algorithm attack the underlying
   elliptic-curve discrete logarithm problem?
3. What quantum resources would a production-scale
   attack require?
4. What post-quantum signature alternatives are available?
5. How could Ethereum migrate existing accounts?

## 7. Next experiment

QS-002 EXP-002:

Implement and validate the secp256k1 mathematical
baseline using a standard cryptographic test vector.

Establish public-key generation, signature verification
and public-key recovery before investigating the quantum
attack model.

## 8. Limitations

- No production Ethereum private keys are used.
- No real wallets are attacked.
- No production-scale quantum attack is claimed.
- Quantum vulnerability is assessed theoretically
  until practical quantum resources become available.

## 9. Primary references

Ethereum transaction documentation:
https://ethereum.org/developers/docs/transactions/

Ethereum account documentation:
https://ethereum.org/whitepaper/

Ethereum secp256k1 implementation:
https://pkg.go.dev/github.com/ethereum/go-ethereum/crypto/secp256k1

NIST – Cryptographic Standards in a Post-Quantum Era:
https://tsapps.nist.gov/publication/get_pdf.cfm?pub_id=934896

Peter Shor – Polynomial-Time Algorithms for Prime
Factorization and Discrete Logarithms:
https://arxiv.org/abs/quant-ph/9508027

## 10. Research status

Baseline documented.
Production cryptography not attacked.
Next: secp256k1 implementation and validation.
