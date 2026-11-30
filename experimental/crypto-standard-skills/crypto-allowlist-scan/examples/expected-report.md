## Crypto allowlist scan: examples/sample-repo

- **Allowlist:** approved-algorithms.md v3.0.0 (as of 2026-10-07)
- **Evidence patterns:** evidence-patterns.md v1.1.0
- **Scope:** `sample-repo/`; excluded: none vendored; test code (`tests/`) excluded from verdict tables
- **Policy:** Cryptography Standard (PSS.PQC); Crypto Standard Guidelines
- **CNSA notes:** none
- **PQ maturity (overall):** Mixed

**How to read this report:** Allowlist verdicts say whether discovered crypto
matches the Cryptography Standard allowlist; `Quantum_Safe` means "matches the
allowlist", not FIPS approval or a cryptographic proof. **Needs Review** covers
`Vulnerable_Crypto` and `UNKNOWN`. **PQ maturity** labels are inferred from
this scan only and are not official product designations. Guidelines findings
are design advice, not allowlist fails. This report is advisory and is not an
RH-SDLC pass/fail result or a compliance certificate.

### Summary

| Metric | Count |
|--------|-------|
| Total findings (unique identifier × use × surface) | 23 |
| Quantum_Safe | 7 |
| Vulnerable_Crypto | 14 |
| UNKNOWN | 2 |
| Needs Review (Vulnerable_Crypto + UNKNOWN) | 16 |
| P1 / P2 / P3 / P4 | 1 / 7 / 7 / 1 |
| PQC protocol blockers (TLS 1.3 unavailable) | 1 |
| Dual-signed objects with PQC present | 0 |
| Guidelines / design findings | 2 |
| Surfaces observed | 9 |
| Non-security hash uses (not scored) | 1 |

### PQ maturity by surface

Only surfaces observed in this scan. Other surfaces may exist.

| Surface | PQ maturity | Default | Also offered | Evidence |
|---------|-------------|---------|--------------|----------|
| TLS (Go API server) | PQ-Capable | X25519 | X25519MLKEM768 | server/main.go:9 |
| TLS (nginx edge) | Not evident | X25519 | prime256v1 | config/nginx.conf:4 |
| TLS (legacy Python client) | Not evident (PQC protocol blocker) | TLS 1.2 only | — | legacy/client.py:7 |
| SSH KEX | PQ-Ready | mlkem768x25519-sha256 | sntrup761x25519-sha512, curve25519-sha256 | config/sshd_config:1 |
| SSH auth | Not evident | ssh-ed25519 | rsa-sha2-512 | config/sshd_config:2 |
| JWT / token | Not evident | ES384 (issue), HS256 (legacy verify) | — | legacy/client.py:11,15 |
| Internal RPC (liboqs pilot) | Not evident | Kyber768 (kex), Dilithium3 (sign) | — | rpc/pqc_pilot.py:4,5 |
| Data at rest (backups, archives) | N/A | AES-256-GCM; ChaCha20-Poly1305 | — | storage/vault.py:13,18 |
| Credential storage | N/A | PBKDF2-HMAC-SHA256 | — | storage/vault.py:22 |

Containerfile sets crypto-policies `DEFAULT` on a RHEL 10 base (Containerfile:2);
system OpenSSL consumers (nginx) would inherit PQC hybrids unless overridden,
but `ssl_ecdh_curve` in nginx.conf overrides it (see GL-POLICY-01). Go does not
consume crypto-policies. The liboqs pilot uses draft CRYSTALS names only, which
are not allowlisted, so the surface is Not evident despite being "PQC".

### PQC protocol blockers

| Location | Evidence | PSS ID | Migration |
|----------|----------|--------|-----------|
| legacy/client.py:7 | `ssl.SSLContext(ssl.PROTOCOL_TLSv1_2)` (exclusive pin) | PSS.PQC.06.02 | Use `PROTOCOL_TLS_CLIENT` with `minimum_version = TLSv1_2`; TLS 1.3 then negotiates and allowlisted hybrid KEX follows the system OpenSSL |

Not a blocker: `MinVersion: tls.VersionTLS12` (server/main.go:8) is a floor;
`ssl_protocols TLSv1.2 TLSv1.3` (config/nginx.conf:3) offers 1.3.

### Needs Review

All rows below carry `requires_manual_review_for_compliance`.

#### Vulnerable_Crypto

| Pri | Location | Occ | Use | Surface | Identifier | Component of | PSS ID | HNDL | pq_capable_ok | Notes |
|-----|----------|-----|-----|---------|------------|--------------|--------|------|---------------|-------|
| P1 | legacy/client.py:7 | 1 | protocol | TLS (legacy Python client) | TLS 1.2 | — | PSS.PQC.06.02 | High | n/a | PQC protocol blocker (see above) |
| P2 | server/main.go:9 | 1 | kex | TLS (Go API server) | X25519 | — | PSS.PQC.04.01 | High | yes | X25519MLKEM768 configurable on same surface (server/main.go:9); listed first, so classical is default; reorder for PQ-Ready |
| P2 | server/main.go:10 | 1 | kex | TLS (Go API server) | ECDHE | TLS_ECDHE_RSA_WITH_AES_256_GCM_SHA384 | PSS.PQC.04.01 | High | yes | TLS 1.2 suite kex component; hybrid groups are TLS 1.3 only; PQ option exists on surface via TLS 1.3 |
| P2 | config/sshd_config:1 | 1 | kex | SSH KEX | sntrup761x25519-sha512 | — | PSS.PQC.04.01 | High | yes | PQ hybrid but NTRU Prime is not on the Standard; `sha512` does not rescue it; mlkem768x25519-sha256 is default on same surface |
| P2 | config/sshd_config:1 | 1 | kex | SSH KEX | curve25519-sha256 | — | PSS.PQC.04.01 | High | yes | classical fallback; PQ default present |
| P2 | config/nginx.conf:4 | 1 | kex | TLS (nginx edge) | X25519 | — | PSS.PQC.04.01 | High | no | no allowlisted group on this surface; add X25519MLKEM768 or drop the override so crypto-policies applies |
| P2 | config/nginx.conf:4 | 1 | kex | TLS (nginx edge) | prime256v1 | — | PSS.PQC.04.01 | High | no | as above |
| P2 | rpc/pqc_pilot.py:4 | 1 | kex | Internal RPC (liboqs pilot) | Kyber768 | — | PSS.PQC.04.01 | High | no | draft name; replace with ML-KEM-768; draft Kyber is not wire-compatible with FIPS 203, so this is a liboqs upgrade, not a rename; does not make the surface PQ-Capable |
| P3 | server/main.go:10 | 1 | sign | TLS (Go API server) | RSA | TLS_ECDHE_RSA_WITH_AES_256_GCM_SHA384 | PSS.PQC.04.01 | none | no | suite auth component; certificate signature algorithm not in fixture |
| P3 | config/sshd_config:2 | 1 | sign | SSH auth | ssh-ed25519 | — | PSS.PQC.04.01 | none | no | no PQC host key algorithm offered |
| P3 | config/sshd_config:2 | 1 | sign | SSH auth | rsa-sha2-512 | — | PSS.PQC.04.01 | none | no | as above |
| P3 | rpc/pqc_pilot.py:5 | 1 | sign | Internal RPC (liboqs pilot) | Dilithium3 | — | PSS.PQC.04.01 | none | no | draft name; replace with ML-DSA-65 (FIPS 204); same liboqs upgrade as the kex row |
| P3 | legacy/client.py:11 | 1 | sign | JWT / token | ES384 | — | PSS.PQC.04.01 | none | no | ECDSA P-384 + SHA-384; SHA-384 part does not satisfy a sign match |
| P3 | legacy/client.py:15 | 1 | hash | JWT / token | SHA-256 | HS256 | PSS.PQC.06.01 | none | n/a | underlying HMAC hash; security-relevant; only SHA-384 / SHA-512 / SHA-3 pass (confirmed 2026-10-07) |

#### UNKNOWN

| Pri | Location | Occ | Use | Surface | Identifier | PSS ID | HNDL | Notes |
|-----|----------|-----|-----|---------|------------|--------|------|-------|
| P3 | storage/vault.py:18 | 1 | encrypt | Data at rest (archives) | ChaCha20-Poly1305 | PSS.PQC.02.01 | Highest | 256-bit AEAD but not AES-256; UNKNOWN by design so engineers confirm the use; key size depends on caller |
| P4 | legacy/client.py:15 | 1 | mac | JWT / token | HS256 | — | Low | allowlist silent for use: mac; underlying hash reported above |

### Dual-signed objects (PQC present)

None observed.

### Quantum_Safe

| Location | Occ | Use | Surface | Identifier | Component of | PSS ID | Matched part |
|----------|-----|-----|---------|------------|--------------|--------|--------------|
| server/main.go:9 | 1 | kex | TLS (Go API server) | X25519MLKEM768 | — | PSS.PQC.04.01 | ML-KEM-768 |
| server/main.go:10 | 1 | encrypt | TLS (Go API server) | AES-256-GCM | TLS_ECDHE_RSA_WITH_AES_256_GCM_SHA384 | PSS.PQC.02.01 | AES-256-GCM |
| server/main.go:8 | 1 | protocol | TLS (Go API server) | TLS 1.3 (floor TLS 1.2, no ceiling) | — | PSS.PQC.06.02 | TLS-1.3 |
| config/nginx.conf:3 | 1 | protocol | TLS (nginx edge) | TLS 1.3 (`ssl_protocols TLSv1.2 TLSv1.3`) | — | PSS.PQC.06.02 | TLS-1.3 |
| config/sshd_config:1 | 1 | kex | SSH KEX | mlkem768x25519-sha256 | — | PSS.PQC.04.01 | ML-KEM-768 |
| storage/vault.py:13 | 1 | encrypt | Data at rest (backups) | AES-256-GCM | — | PSS.PQC.02.01 | AES-256 (`bit_length=256`, storage/vault.py:8) + GCM |
| storage/vault.py:22 | 1 | pwhash | Credential storage | PBKDF2 | PBKDF2-HMAC-SHA256 | PSS.PQC.06.01 | PBKDF2 (PRF SHA-256, 600,000 iterations) |

### Non-security hash uses (not scored)

| Location | Occ | Identifier | Why non-security |
|----------|-----|------------|------------------|
| legacy/client.py:20 | 1 | SHA-256 | content-addressed cache key; comment and name confirm no trust decision |

Test-only (excluded from verdicts): `hashlib.md5` in tests/test_legacy.py:6, negative fixture.

### Guidelines / design findings

| Check ID | Location | Evidence | Related PSS | Severity | Notes |
|----------|----------|----------|-------------|----------|-------|
| GL-POLICY-01 | config/nginx.conf:4 | `ssl_ecdh_curve X25519:prime256v1` overrides system crypto-policies on a RHEL 10 image that sets `DEFAULT` (Containerfile:2) | PSS.PQC.06.03 | Medium | Removing the override would inherit PQC hybrids from policy |
| GL-AGILITY-01 | server/main.go:9-10 | `CurvePreferences` and `CipherSuites` hardcoded in source | PSS.PQC.03.01 | Medium | Load from config so group order can change without a rebuild |

### Recommended next steps

1. Run `remediation-selection` on this report.
2. Clear the PQC protocol blocker in legacy/client.py.
3. Work Needs Review rows by priority; `pq_capable_ok: no` rows (nginx edge, SSH auth, JWT) need an allowlisted path added.
4. Upgrade the liboqs pilot (rpc/pqc_pilot.py) to ML-KEM-768 / ML-DSA-65; draft Kyber / Dilithium must not ship.
5. Move the Go API server TLS surface to PQ-Ready by preferring X25519MLKEM768.
6. Resolve GL-POLICY-01 and GL-AGILITY-01.
7. Resolve UNKNOWN rows: engineers confirm the ChaCha20-Poly1305 use in storage/vault.py; HMAC stays open pending the Standard.
8. Re-scan after changes.
