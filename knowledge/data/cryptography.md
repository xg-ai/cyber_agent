# Cryptography

Essential cryptographic concepts, algorithms, and best practices for security professionals.

## Core Concepts

### Confidentiality, Integrity, Authenticity (CIA)
- **Confidentiality**: Encryption ensures only authorized parties can read data
- **Integrity**: Hashing/MAC ensures data has not been tampered with
- **Authenticity**: Digital signatures prove the identity of the sender
- **Non-repudiation**: Sender cannot deny having sent the message

### Kerckhoffs's Principle
> A cryptosystem should be secure even if everything about the system, except the key, is public knowledge.

**Implication**: Security through obscurity is not security. Use open, peer-reviewed algorithms.

## Symmetric Encryption

Same key for encryption and decryption. Fast, suitable for bulk data.

| Algorithm | Key Size | Block Size | Status |
|-----------|----------|------------|--------|
| AES-128/256 | 128/256 bits | 128 bits | Current standard |
| ChaCha20 | 256 bits | Stream | Modern, fast in software |
| DES | 56 bits | 64 bits | BROKEN - Do not use |
| 3DES | 168 bits* | 64 bits | Deprecated |
| RC4 | Variable | Stream | BROKEN - Do not use |

### AES Modes of Operation
- **GCM (Galois/Counter Mode)**: Authenticated encryption (recommended). Provides both confidentiality AND integrity.
- **CBC (Cipher Block Chaining)**: Requires IV, no built-in authentication. Vulnerable to padding oracle attacks.
- **ECB (Electronic Codebook)**: NEVER use. Same plaintext = same ciphertext block.
- **CTR (Counter)**: Turns block cipher into stream cipher. Fast, parallelizable.

### Key Management
- Use cryptographically secure random number generators (CSPRNG)
- Never hardcode keys in source code
- Rotate keys regularly
- Use key derivation functions: PBKDF2, bcrypt, scrypt, Argon2

## Asymmetric Encryption (Public Key)

Different keys for encryption and decryption. Slower, used for key exchange and signatures.

### RSA (Rivest-Shamir-Adleman)
- Key sizes: 2048-bit minimum, 4096-bit recommended for long-term
- Based on difficulty of factoring large prime products
- Common uses: TLS certificates, SSH keys, digital signatures
- **Vulnerabilities**: Weak keys, timing attacks, side-channel attacks

### Elliptic Curve Cryptography (ECC)
- Key sizes: 256-bit ECC ≈ 3072-bit RSA security
- Algorithms: ECDSA (signatures), ECDH (key exchange), Ed25519 (modern signing)
- Faster, smaller keys, less computation than RSA
- **Curves to use**: Curve25519, P-256, P-384
- **Curves to avoid**: P-224, secp256k1 (Bitcoin okay, not for general crypto)
- **Dual_EC_DRBG**: Backdoored by NSA - NEVER use

### Diffie-Hellman Key Exchange
- Enables two parties to establish shared secret over insecure channel
- DH parameters must be at least 2048-bit
- Use ECDH (Elliptic Curve DH) for better performance

## Hash Functions

One-way function mapping arbitrary data to fixed-size output.

| Algorithm | Output Size | Status |
|-----------|-------------|--------|
| SHA-256 | 256 bits | Recommended |
| SHA-512 | 512 bits | Recommended |
| SHA-3 | Variable | Recommended (new standard) |
| BLAKE3 | Variable | Modern, very fast |
| SHA-1 | 160 bits | BROKEN - Do not use |
| MD5 | 128 bits | BROKEN - Do not use |

### Hash Applications
- **Password storage**: Use specialized algorithms (bcrypt, scrypt, Argon2), NOT general hashes
- **File integrity**: SHA-256 checksums
- **Digital signatures**: Sign the hash, not the full message
- **Blockchain**: PoW hash puzzles, Merkle trees
- **HMAC**: Keyed hash for message authentication: `HMAC-SHA256(key, message)`

## Password Hashing

Never store passwords in plaintext. Use algorithms designed for password storage.

### Algorithms (best to worst)
1. **Argon2id** - Winner of PHC (2015). Memory-hard + time-hard. Best choice.
2. **scrypt** - Memory-hard. Good alternative.
3. **bcrypt** - Time-hard. Cost factor >= 12. Widely supported.
4. **PBKDF2** - Time-hard only. Can be parallelized. Minimum 100,000 iterations.

### Parameters
- Use unique salt per password (at least 16 bytes from CSPRNG)
- Tune work factor to ~100ms per hash
- Argon2id: memory=64MB, iterations=3, parallelism=4

## TLS (Transport Layer Security)

### TLS 1.3 (Current, 2018)
- Simplified handshake (1-RTT, 0-RTT for resumption)
- Removes all legacy algorithms (RC4, DES, MD5, SHA-1)
- Forward secrecy by default
- Only AEAD ciphers (AES-GCM, ChaCha20-Poly1305)

### Best Practices
- Minimum TLS 1.2, prefer TLS 1.3
- Disable compression (CRIME attack)
- Use only strong cipher suites, prefer AEAD
- Enable Perfect Forward Secrecy (ECDHE)
- Use HSTS to prevent downgrade attacks
- Certificate: 2048-bit RSA or ECDSA P-256 minimum

## Digital Certificates and PKI

### X.509 Certificate Structure
- Subject (who owns this cert)
- Issuer (which CA signed it)
- Validity period (notBefore, notAfter)
- Public key + algorithm
- Signature (CA's signature over the above)

### Certificate Validation
1. Signature verification (chain of trust to root CA)
2. Not expired
3. Not revoked (CRL or OCSP check)
4. Subject matches the hostname (CN or SAN)

## Post-Quantum Cryptography (PQC)

Algorithms resistant to attacks by quantum computers (Shor's algorithm breaks RSA/ECC).

### NIST PQC Standards (2024)
- **ML-KEM (CRYSTALS-Kyber)**: Key encapsulation mechanism
- **ML-DSA (CRYSTALS-Dilithium)**: Digital signatures
- **SLH-DSA (SPHINCS+)**: Hash-based signatures (conservative choice)

### Migration Strategy
- Inventory all cryptographic usage
- Implement crypto-agility
- Use hybrid schemes during transition (RSA + PQC together)
- Plan for longer transition timelines
