# Approved algorithms (derived allowlist)

**Status:** Approved algorithms for `crypto-allowlist-scan` and `remediation-selection`
**Version:** 3.0.0
**As of:** 2026-10-07
**Normative source:** [Cryptography Standard](https://prodsec.pages.redhat.com/prodsec-docs/policies/cryptography-standard/) (`PSS.PQC.*`)
**Guidance (non-normative):** [Crypto Standard Guidelines](https://gitlab.cee.redhat.com/product-security/security-architecture-guidelines/-/blob/main/Guidelines/Technologies/Crypto_Standard_Guidelines.md)

If this file disagrees with the live Cryptography Standard, **the live standard
wins**. Refresh this file when the standard's `approval_date` / `next_review_by`
moves, and bump **Version** (see Maintenance).

> **For non-Red Hat users.** This allowlist is derived from the Red Hat
> Cryptography Standard, which aligns with NIST FIPS 203/204/205 and CNSA 2.0.
> Organizations can adapt this file to their own policies — edit the Match name
> tables, replace PSS.PQC IDs with your own requirement identifiers, and review
> the two org-specific decisions flagged with ⚙️ below (SHA-256, ChaCha20-Poly1305).
>
> | PSS.PQC ID | NIST / public equivalent |
> |------------|--------------------------|
> | PSS.PQC.00.01 | CNSA 2.0 suite (ML-KEM-1024, ML-DSA-87, SHA-384+, AES-256) |
> | PSS.PQC.02.01 | NIST SP 800-38D (AES-256 + AEAD mandatory) |
> | PSS.PQC.03.01 | Crypto agility (don't hardcode algorithms) |
> | PSS.PQC.04.01 | FIPS 203/204/205 PQC deployment |
> | PSS.PQC.06.01 | FIPS 180-4 / FIPS 202 (SHA-384+, SHA-3; Argon2 / PBKDF2 for passwords) |
> | PSS.PQC.06.02 | RFC 8446 (TLS 1.3 by default) |
> | PSS.PQC.06.03 | System crypto-policies / FIPS provider |

> **Canonical copy:** `crypto-allowlist-scan/reference/approved-algorithms.md`.
> `remediation-selection/reference/approved-algorithms.md` is a byte-identical
> copy so each skill is self-contained. Edit the canonical copy, then sync.

## How scanners must use this file

| Verdict | When |
|---------|------|
| `Quantum_Safe` | After use-scoped parse-and-match, the identifier (or the relevant component of a composite identifier) contains a part that matches a **Match name** whose **Use** includes the finding's use |
| `Vulnerable_Crypto` | No part matches a Match name for that use, **and** this file has rows for that use (fail by omission) |
| `UNKNOWN` | Unparseable; **or** use cannot be determined; **or** this file has **no rows at all** for that use (`mac`, non-password `kdf`); **or** non-`AES-256` 256-bit AEAD under `PSS.PQC.02.01` |

`Quantum_Safe` means "matches the derived allowlist". It is not a cryptographic
proof and does not imply FIPS approval.

### Matching procedure

1. **Classify use first** (`kex`, `sign`, `encrypt`, `hash`, `mac`, `kdf`,
   `pwhash`, `protocol`, `non-security`, `unknown`). See the scanner skill.
2. **Decompose composite identifiers** into components, each with its own use
   (see Composite identifiers below). Score each component separately.
3. **Parse** each component into parts (split on `-`, `_`, `/`, `,`, `.`,
   CamelCase boundaries and digit boundaries) and **normalize** with Aliases.
4. **Match, scoped by use.** A part matches **only** if a row below lists that
   Match name **and** the row's Use includes the component's use (or `any`).
   Hash, mode, and size tokens (`SHA-384`, `GCM`, `768`) **never** satisfy a
   `kex` or `sign` match.
5. **Hybrid rule (kex / sign only).** A kex or sign component is
   `Quantum_Safe` if **any** part normalizes to an allowlisted PQC family name
   for that use (`ML-KEM*`, `ML-DSA*`, `SLH-DSA`, `LMS`, `XMSS`). Classical
   parts alongside it do not cause failure. Pre-standard draft names
   (`Kyber*`, `Dilithium*`, `X25519Kyber768Draft00`) do **not** normalize to
   a family name and never satisfy this rule (see Draft names).
6. **Symmetric rule (encrypt).** `Quantum_Safe` only when the same identifier
   or an adjacent config context names **AES-256** (or `AES` with a 256-bit
   key size) **and** an AEAD mode (`GCM`, `CCM`). See Symmetric encryption.
7. **Silence rule.** If this file has no rows for the component's use, the
   verdict is `UNKNOWN` with note `allowlist silent for use: <use>`, not
   `Vulnerable_Crypto`.
8. Do **not** maintain a banlist here. Do **not** enumerate hybrid suite names.
9. There is **one** allowlist, no profiles. Optional CNSA notes never change
   the verdict.

### Composite identifiers

| Shape | Components and uses | Example |
|-------|---------------------|---------|
| TLS 1.2 cipher suite `TLS_<KEX>_<AUTH>_WITH_<ENC>_<HASH>` | kex = `<KEX>`; sign = `<AUTH>`; encrypt = `<ENC>`; hash = `<HASH>` (PRF, informational) | `TLS_ECDHE_RSA_WITH_AES_256_GCM_SHA384` → kex ECDHE → `Vulnerable_Crypto`; sign RSA → `Vulnerable_Crypto`; encrypt AES-256-GCM → `Quantum_Safe` |
| TLS 1.3 cipher suite `TLS_<ENC>_<HASH>` | encrypt = `<ENC>` only; **KEX comes from groups config, not the suite** | `TLS_AES_256_GCM_SHA384` → encrypt `Quantum_Safe`; kex scored from `groups` / `CurvePreferences` |
| TLS named group / `CurvePreferences` | kex | `X25519MLKEM768` → `Quantum_Safe`; `X25519` → `Vulnerable_Crypto` |
| SSH KEX `<kex>-<hash>[@domain]` | kex = `<kex>`; trailing hash is part of the construction, informational | `mlkem768x25519-sha256` → `Quantum_Safe`; `sntrup761x25519-sha512` → `Vulnerable_Crypto` (NTRU Prime is not on the Standard; `sha512` does not rescue it); `curve25519-sha256` → `Vulnerable_Crypto` |
| SSH host key / pubkey alg | sign | `ssh-ed25519`, `rsa-sha2-512`, `ecdsa-sha2-nistp256` → `Vulnerable_Crypto` |
| JWS / JWT `alg` | sign (`RS*`, `PS*`, `ES*`, `EdDSA`); mac (`HS*`) | `ES384` = ECDSA P-384 + SHA-384 → sign `Vulnerable_Crypto`; `HS256` → mac `UNKNOWN` (silence rule) |
| JWE `alg` / `enc` | kex = `alg` (`RSA-OAEP*`, `ECDH-ES*`); encrypt = `enc` (`A256GCM`, `A128CBC-HS256`) | `RSA-OAEP-256` → kex `Vulnerable_Crypto`; `A256GCM` → encrypt `Quantum_Safe` |
| IKE / IPsec proposal `enc-integ-prf;dh` | encrypt; mac; kdf; kex | `aes256gcm16-prfsha384;x25519` → encrypt `Quantum_Safe`; kex `Vulnerable_Crypto` |
| Signature-with-hash OID names | sign = algorithm; hash informational | `ecdsa-with-SHA384`, `sha512WithRSAEncryption` → sign `Vulnerable_Crypto` |
| Password KDF with PRF | pwhash = outer algorithm | `PBKDF2-HMAC-SHA256` → pwhash `Quantum_Safe` (PBKDF2); note PRF and iteration count |

A composite identifier yields **one finding per component**. Report them as
separate rows sharing the same location.

---

## Aliases (normalize before match)

Case-insensitive. Apply before matching.

| Observed | Normalize to |
|----------|--------------|
| `MLKEM`, `ML-KEM`, `ML_KEM` | `ML-KEM` |
| `MLKEM512`, `ML-KEM-512` | `ML-KEM-512` |
| `MLKEM768`, `ML-KEM-768` | `ML-KEM-768` |
| `MLKEM1024`, `ML-KEM-1024` | `ML-KEM-1024` |
| `MLDSA`, `ML-DSA`, `ML_DSA` | `ML-DSA` |
| `MLDSA44`, `ML-DSA-44` | `ML-DSA-44` |
| `MLDSA65`, `ML-DSA-65` | `ML-DSA-65` |
| `MLDSA87`, `ML-DSA-87` | `ML-DSA-87` |
| `SLHDSA`, `SLH-DSA`, `SPHINCS+`, `SPHINCS`, `SLH-DSA-SHA2-*`, `SLH-DSA-SHAKE-*` | `SLH-DSA` |
| `LMS`, `HSS/LMS`, `HSS` | `LMS` |
| `XMSS`, `XMSSMT`, `XMSS^MT` | `XMSS` |
| `AES256`, `AES-256`, `AES_256`, `aes256` | `AES-256` |
| `AES256GCM`, `AES-256-GCM`, `AES_256_GCM`, `A256GCM`, `aes256gcm16` | `AES-256-GCM` |
| `AES256CCM`, `AES-256-CCM`, `AES_256_CCM`, `aes256ccm16` | `AES-256-CCM` |
| `SHA384`, `SHA-384`, `SHA_384`, `sha384` | `SHA-384` |
| `SHA512`, `SHA-512`, `SHA_512`, `sha512` | `SHA-512` |
| `SHA3`, `SHA-3`, `SHA3-256/384/512`, `SHAKE128/256` | `SHA-3` |
| `TLS1.3`, `TLSv1.3`, `TLSv1_3`, `VersionTLS13`, `TLS_1_3`, `PROTOCOL_TLS` (Python, negotiates highest) | `TLS-1.3` |
| `PBKDF2`, `PBKDF2-HMAC-*`, `pbkdf2_sha256` | `PBKDF2` |
| `Argon2`, `Argon2id`, `Argon2i`, `Argon2d` | `Argon2` |

Family tokens match size-specific names and vice versa: part `ML-KEM-768`
matches Match name `ML-KEM` **and** `ML-KEM-768`.

---

## Draft names (flag for replacement)

Pre-standard CRYSTALS names must not appear in production. They are **not**
aliases: do not normalize them to `ML-KEM` / `ML-DSA`, and they never satisfy
the hybrid rule. A kex or sign component whose only PQC part is a draft name
→ `Vulnerable_Crypto` with note `draft name; replace with <target>`.

| Observed (case-insensitive) | Use | Replacement target |
|-----------------------------|-----|--------------------|
| `Kyber`, `CRYSTALS-Kyber` (unsized) | kex | `ML-KEM` (size from context) |
| `Kyber512` | kex | `ML-KEM-512` |
| `Kyber768`, `X25519Kyber768Draft00`, `SecP256r1Kyber768Draft00` | kex | `ML-KEM-768` (`X25519MLKEM768` / `SecP256r1MLKEM768` for the hybrids) |
| `Kyber1024` | kex | `ML-KEM-1024` |
| `Dilithium`, `CRYSTALS-Dilithium` (unsized) | sign | `ML-DSA` (size from context) |
| `Dilithium2` | sign | `ML-DSA-44` |
| `Dilithium3` | sign | `ML-DSA-65` |
| `Dilithium5` | sign | `ML-DSA-87` |

Draft Kyber / Dilithium are not wire-compatible with final FIPS 203 / 204, so
the fix is a library or algorithm-ID upgrade, not a rename. A draft name on a
surface does **not** make the surface PQ-Capable; `pq_capable_ok` is judged on
allowlisted names only.

---

## Key encapsulation / key establishment (`use: kex`)

Covers KEM, key agreement, and asymmetric key transport / wrap (e.g. RSA-OAEP).

| Match name | Use | PSS ID | Notes |
|------------|-----|--------|-------|
| `ML-KEM` | kex | PSS.PQC.04.01, PSS.PQC.00.01 | FIPS 203; family match |
| `ML-KEM-512` | kex | PSS.PQC.04.01 | Lower margin than 768/1024 |
| `ML-KEM-768` | kex | PSS.PQC.04.01 | Common hybrid/pure size |
| `ML-KEM-1024` | kex | PSS.PQC.00.01, PSS.PQC.04.01 | Common CNSA 2.0 choice |

Hybrids (`X25519MLKEM768`, `SecP256r1MLKEM768`, `SecP384r1MLKEM1024`,
`mlkem768x25519-sha256`) are `Quantum_Safe` via the hybrid rule. Identifiers
with no allowlisted kex part (`X25519`, `ECDHE`, `secp384r1`, `RSA-OAEP`,
`sntrup761x25519-sha512`, `ffdhe2048`) → `Vulnerable_Crypto`.

---

## Digital signatures (`use: sign`)

| Match name | Use | PSS ID | Notes |
|------------|-----|--------|-------|
| `ML-DSA` | sign | PSS.PQC.04.01, PSS.PQC.00.01 | FIPS 204; family match |
| `ML-DSA-44` | sign | PSS.PQC.04.01 | Lower margin than 65/87 |
| `ML-DSA-65` | sign | PSS.PQC.04.01 | Common size |
| `ML-DSA-87` | sign | PSS.PQC.00.01, PSS.PQC.04.01 | Common CNSA 2.0 choice |
| `SLH-DSA` | sign | PSS.PQC.04.01 | FIPS 205 |
| `LMS` | sign | PSS.PQC.04.01 | Firmware / software update verification |
| `XMSS` | sign | PSS.PQC.04.01 | Firmware / software update verification |

A single signature with no allowlisted part (`RSA`, `ECDSA`, `Ed25519`,
`ES384`, `rsa-sha2-512`) → `Vulnerable_Crypto`. If the **same object** is
dual-signed and at least one signature is allowlisted, do **not** list the
classical co-signature under `Vulnerable_Crypto` (see scanner skill → Dual
signatures).

---

## Symmetric encryption (`use: encrypt`)

| Match name | Use | PSS ID | Notes |
|------------|-----|--------|-------|
| `AES-256-GCM` | encrypt | PSS.PQC.02.01 | AEAD |
| `AES-256-CCM` | encrypt | PSS.PQC.02.01 | AEAD |
| `AES-256` + AEAD mode in context | encrypt | PSS.PQC.02.01 | e.g. `AES` with `key_size=256` and `modes.GCM(...)` in the same call; cite both locations |

`GCM` and `CCM` are **mode tokens, not Match names**. They never match on
their own. `AES-128-GCM` → `Vulnerable_Crypto` (below 256-bit). `GCM` with an
undetermined key size → `UNKNOWN`.

| Case | Verdict | Notes |
|------|---------|-------|
| AES-256 with GCM or CCM | `Quantum_Safe` | |
| AES-256 without an AEAD mode (CBC, CTR, ECB, XTS, KW) | `UNKNOWN` | `requires_manual_review_for_compliance`; PSS.PQC.02.01 requires AEAD; note mode |
| Not AES-256 but 256-bit AEAD (ChaCha20-Poly1305, XChaCha20-Poly1305) | `UNKNOWN` | **By design:** engineers confirm the use in manual review; `requires_manual_review_for_compliance` against PSS.PQC.02.01; never Quantum_Safe. ⚙️ **Org-specific:** ChaCha20-Poly1305 is widely considered quantum-safe (256-bit key, AEAD). If your policy approves it, add a `ChaCha20-Poly1305` Match name row to the encrypt table above |
| Below 256-bit key (AES-128, AES-192) in **any** mode, GCM / CCM included; 3DES, RC4, Blowfish; non-AEAD non-AES | `Vulnerable_Crypto` | AEAD does not rescue a sub-256-bit key |
| Key size or mode cannot be determined | `UNKNOWN` | Follow the key parameter; add PSS.PQC.02.01 review note |

---

## Hashing (`use: hash`)

Applies to **security-relevant** hashing (signatures, certificates, integrity
with a trust decision, HMAC/KDF input hash). Non-security hashing (content
addressing, cache keys, deduplication, git object IDs, bloom filters) is
`use: non-security` and is **not scored** (see scanner skill).

| Match name | Use | PSS ID | Notes |
|------------|-----|--------|-------|
| `SHA-384` | hash | PSS.PQC.06.01, PSS.PQC.00.01 | |
| `SHA-512` | hash | PSS.PQC.06.01, PSS.PQC.00.01 | |
| `SHA-3` | hash | PSS.PQC.06.01 | Family; SHA3-256/384/512, SHAKE |

Security-relevant `SHA-256`, `SHA-224`, `SHA-1`, `MD5` → `Vulnerable_Crypto`
(`PSS.PQC.06.01`). Confirmed with the Standard owner (2026-10-07): only
SHA-384, SHA-512 and SHA-3 are allowlisted. Anything else fails and, like every
other fail, stays in Needs Review for manual confirmation.

⚙️ **Org-specific decision: SHA-256.** This allowlist fails SHA-256 for
security-relevant hashing because the Cryptography Standard requires minimum
384-bit hash output. Many organizations consider SHA-256 acceptable for
non-CNSA use cases. If your policy approves SHA-256, add a `SHA-256` Match
name row to the table above.

---

## Password hashing (`use: pwhash`)

| Match name | Use | PSS ID | Notes |
|------------|-----|--------|-------|
| `Argon2` | pwhash | PSS.PQC.06.01 | Prefer Argon2id |
| `PBKDF2` | pwhash | PSS.PQC.06.01 | Note PRF and iteration count in finding |

`bcrypt`, `scrypt`, `crypt(3)`, unsalted hashes → `Vulnerable_Crypto` by
omission.

---

## Key derivation, non-password (`use: kdf`)

**No rows.** The derived allowlist is silent on HKDF, TLS exporters, SP 800-108
KDFs, and X9.63 KDF. Under the silence rule these are `UNKNOWN` with note
`allowlist silent for use: kdf`, `requires_manual_review_for_compliance`. Report
the underlying hash as a separate `hash` component.

---

## Message authentication (`use: mac`)

**No rows.** HMAC, CMAC, GMAC, Poly1305 (standalone), KMAC and JWT `HS*` are
`UNKNOWN` with note `allowlist silent for use: mac`,
`requires_manual_review_for_compliance`. Report the underlying hash (for HMAC)
as a separate `hash` component so a weak PRF is still visible.

---

## Protocols (`use: protocol`)

| Match name | Use | PSS ID | Notes |
|------------|-----|--------|-------|
| `TLS-1.3` | protocol | PSS.PQC.06.02 | Default required; only TLS version with standardized PQC KEX |

Forced TLS 1.2 / 1.1 / 1.0 / SSL (a **ceiling** or an **exclusive** pin, not
a floor) → `Vulnerable_Crypto` and a **PQC protocol blocker** in the scanner
skill. A TLS 1.2 **floor** (`MinVersion: tls.VersionTLS12`,
`ssl_protocols TLSv1.2 TLSv1.3`) is not a blocker.

Other protocols (SSH, IPsec/IKEv2, WireGuard, Kerberos) have no protocol-level
row. Score their algorithm identifiers by component; do not emit a `protocol`
verdict for them.

---

## Optional CNSA notes (guidance only)

If the user, product requirements, or customer profile call for CNSA 2.0, add
remediation notes (prefer ML-KEM-1024, ML-DSA-87, SHA-384/SHA-512, AES-256).
Those notes never change the allowlist verdict.

---

## Maintenance

| Field | Value |
|-------|-------|
| Version | 3.0.0 |
| Derived from | PSS.PQC.00.01, .02.01, .04.01, .06.01, .06.02 (scanner also uses .03.01, .06.03) |
| Standard approved | 2026-08-04 |
| Standard review by | 2027-08-01 |
| PSS.PQC.00 transition | Effective until late 2027 |
| Last reviewed against standard | 2026-09-29 |
| Owner decisions recorded | 2026-10-07 (crypto-standard-skills MR !1 discussion) |
| Owners | Update with Cryptography Standard revisions |

**Versioning:** bump MAJOR when a Match name is added or removed or a verdict
rule changes; MINOR for new aliases or composite shapes; PATCH for wording.
Record the version in every scan report header. Log changes in `CHANGELOG.md`.

**Match names** may be added or changed **only** when the live Cryptography
Standard is updated. Do not grow the allowlist from Guidelines, product
preference, CNSA preference alone, or local judgment. **Aliases** may be added
for spelling/normalization only. Do not add classical-only KEX/sign entries
"for hybrid support"; the hybrid rule handles those.

**Open questions to confirm against the live Standard at next refresh** (the
derived file currently leaves these `UNKNOWN` under the silence rule):

- `HMAC` (and which hash families) for `mac`
- `HKDF` / SP 800-108 for non-password `kdf`

**Resolved 2026-10-07** (Standard owner, MR !1 discussion):

- Security-relevant hashing: only SHA-384, SHA-512 and SHA-3 pass; SHA-256
  fails (`Vulnerable_Crypto`, stays in Needs Review).
- AES-128 / AES-192 fail in every mode, AEAD included.
- ChaCha20-Poly1305 stays `UNKNOWN` by design so engineers confirm it in
  manual review.
- `Kyber` / `Dilithium` are no longer aliases; they are flagged for
  replacement with `ML-KEM` / `ML-DSA` (see Draft names).
