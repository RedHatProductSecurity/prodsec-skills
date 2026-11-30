# Cryptography Standard Guidelines checks

**Status:** Guideline checks for `crypto-allowlist-scan`  
**Version:** 1.1.0  
**As of:** 2026-10-05  
**Source:** [Crypto Standard Guidelines](https://gitlab.cee.redhat.com/product-security/security-architecture-guidelines/-/blob/main/Guidelines/Technologies/Crypto_Standard_Guidelines.md)  
**Normative override:** [Cryptography Standard](https://prodsec.pages.redhat.com/prodsec-docs/policies/cryptography-standard/) (`PSS.PQC.*`)

These are **design / implementation / configuration** checks. They are **not**
allowlist membership. Do **not** use them to set `Quantum_Safe`,
`Vulnerable_Crypto`, or `UNKNOWN`.

Most checks map to Crypto Standard Guidelines themes. Some (notably
**GL-LIB-01**) are **Cryptography Standard–backed** (`PSS.PQC.01.*`) and only
live in this file so they can be reported under **Guidelines / design
findings** — they are not invented Guidelines text.

Report hits under **Guidelines / design findings** in the scan report. Cite
the guideline section and related `PSS.PQC.*` ID when possible.

If this file disagrees with the live Guidelines or Cryptography Standard, the
**live documents win** (Cryptography Standard overrides Guidelines).

## How scanners must use this file

1. Run allowlist parse-and-match first (`approved-algorithms.md`).
2. Optionally evaluate each check below when evidence appears in code, config,
   or docs.
3. For each hit: location, evidence, check ID, severity suggestion, notes.
4. Formal exceptions (ProdSec-approved) → note “may have exception”; do not
   invent exception status.

Suggested severity: **High** / **Medium** / **Low** / **Info** (advisory only).

## Glossary (transition constructions)

| Term | Meaning (for this skill) |
|------|--------------------------|
| **Hybrid (PQ/T) KEX** | Classical + PQC key establishment combined (e.g. X25519 + ML-KEM) in one negotiated construction |
| **Dual-sign** | Two **independent** signatures on the same object (classical + PQC); transition OR-verify |
| **Composite signature** | Single combined signature scheme binding classical+PQC; **discouraged** vs dual-sign (`PSS.PQC.00.01`) |
| **Pure PQC** | PQC-only (no classical component) where appropriate |

---

## Design

### GL-HYBRID-01 — Hybrid-first key exchange (transition)

| Field | Value |
|-------|-------|
| Guideline | Hybrid Cryptography Bridge |
| Related PSS | PSS.PQC.00.01, PSS.PQC.00.02 |
| Look for | TLS/KEX paths that are classical-only during transition with no hybrid or allowlisted PQ option offered |
| Good signal | Hybrid groups (classical + ML-KEM) or configurable allowlisted PQ KEX |
| Finding | Prefer hybrid-first (or dual path) for KEX during transition; classical-only KEX increases HNDL risk |
| Severity | Medium (High if HNDL Highest/High on that surface) |

Allowlist / `pq_capable_ok` already cover pass/fail and Capable notes. Use this
check for **design guidance** when the surface is classical-default without a
hybrid story.

### GL-DUALSIGN-01 — Dual-signing vs composite signatures

| Field | Value |
|-------|-------|
| Guideline | Hybrid Cryptography Bridge (signatures); Cryptography Standard PSS.PQC.00.01 |
| Related PSS | PSS.PQC.00.01, PSS.PQC.00.04, PSS.PQC.00.07, PSS.PQC.00.08 |
| Look for | Composite / combined signature schemes that bind classical+PQC into one inseparable construction; missing dual-sign where artifact/boot verify needs transition interoperability |
| Good signal | Two independent signatures (dual-sign); OR verify during transition where required |
| Finding | Prefer dual-signing over composite signatures; dual-sign + OR verify is the transition model |
| Severity | Medium |

Do **not** list classical co-signatures under `Vulnerable_Crypto` when the object
is dual-signed with allowlisted PQC (see scanner skill).

### GL-DUALSIGN-02 — Dual-sign verification policy (OR during transition)

| Field | Value |
|-------|-------|
| Guideline | Hybrid Cryptography Bridge; Cryptography Standard dual-sign / OR policy |
| Related PSS | PSS.PQC.00.08, PSS.PQC.00.07 |
| Look for | Verifiers that require **both** signatures always (AND) instead of transition OR policy |
| Good signal | Transition: success if **at least one** of classical or PQC validates and chains to a trusted anchor (OR); path to PQ-only verify by end of transition |
| Finding | Align verification policy with transition OR logic (and documented end-state PQ-only) |
| Severity | Medium |

Unrecognized-PQC fail-open when classical is valid → **`GL-FAILOPEN-01`**
(`PSS.PQC.00.09`), not this check alone.

### GL-FAILOPEN-01 — Unknown PQC signature fail-open (transition)

**Source:** Cryptography Standard `PSS.PQC.00.09` (transition). Complements
`GL-DUALSIGN-02` OR-verify policy.

| Field | Value |
|-------|-------|
| Guideline | Cryptography Standard transition — unrecognized PQC signature handling |
| Related PSS | PSS.PQC.00.09, PSS.PQC.00.08 |
| Look for | Runtimes/verifiers (e.g. container/image verify, Podman, CRI-O, custom artifact verify) that **hard-fail** the whole verify when a PQC signature format is unrecognized, even if a valid classical signature is present; missing explicit fail-open config for unknown PQC sig during transition |
| Good signal | On unrecognized PQC signature format, fail-open **for that unknown signature only** when a valid classical signature is present and chains to a trusted anchor; documented transition → PQ-only end state |
| Finding | Configure fail-open for unknown PQC signature formats during transition when classical validation succeeds (`PSS.PQC.00.09`); do not reject the artifact solely because the PQC half is unrecognized |
| Severity | Medium (High if production dual-sign verify blocks releases/boots on unknown PQC format) |

### GL-SIGNAPI-01 — Algorithm-managed signing (no app-selected digest for PQC)

| Field | Value |
|-------|-------|
| Guideline | Signature API Refactoring |
| Related PSS | PSS.PQC.04.01 |
| Look for | Call sites that force a digest parameter for ML-DSA / SLH-DSA; legacy raw signature APIs that sign undigested messages (unhashed signing) |
| Good signal | Digest deferred to the crypto module for PQC; digest optional/null where APIs still require a parameter; legacy uses high-level Sign+Digest APIs (not raw sign) |
| Finding | Update signing APIs for algorithm-managed digests (ML-DSA / SLH-DSA); keep legacy on Sign+Digest, not raw/unhashed sign |
| Severity | Medium |

### GL-CHAIN-01 — Hybrid / PQC certificate chain validation

| Field | Value |
|-------|-------|
| Guideline | Hybrid Chain Validation |
| Related PSS | PSS.PQC.04.01, PSS.PQC.00.01 |
| Look for | Acceptance of a PQC leaf (e.g. ML-DSA) under a classical-only chain/root; incomplete chain checks for PQC leaves |
| Good signal | If leaf is PQC, chain to trust anchor is PQC (or otherwise policy-compliant end-to-end) |
| Finding | PQC leaf with classical-only chain is a security failure — fix chain validation |
| Severity | High |

### GL-KEYSEP-01 — Key separation by purpose

| Field | Value |
|-------|-------|
| Guideline | Key Separation |
| Related PSS | PSS.PQC.05.01 |
| Look for | Same key material used for encryption and signing/authorization; shared keys across unrelated purposes |
| Good signal | Distinct keys per purpose; documented ProdSec exception if reused |
| Finding | Do not reuse keys across encryption and signing/auth; separate keys by purpose |
| Severity | High |

---

## Implementation

### GL-MTU-01 — PQC packet / handshake size testing

| Field | Value |
|-------|-------|
| Guideline | Packet Sizes |
| Related PSS | PSS.PQC.00.06, PSS.PQC.00.11 (size/compat themes) |
| Look for | TLS/PQC enablement with no evidence of large-handshake / low-MTU testing; timeouts on PQC handshakes |
| Good signal | Tests or docs for low-MTU / large certificate-signature paths |
| Finding | Validate PQC handshake and signature sizes on low-MTU links |
| Severity | Low / Info (raise if production PQC TLS is on without testing) |

### GL-NONCE-01 — Nonce reuse and AES-GCM with static keys

| Field | Value |
|-------|-------|
| Guideline | Nonce Reuse |
| Related PSS | PSS.PQC.02.01, PSS.PQC.05.01 |
| Look for | Fixed/reused nonces with AES-GCM or ECDSA (or similar); AES-GCM with long-term static keys without exception |
| Good signal | Unique nonces; AES-GCM with ephemeral/session keys; formal exception if static-key GCM is required |
| Finding | Never reuse nonces (incl. AES-GCM / ECDSA); avoid AES-GCM with long-term static keys without exception |
| Severity | High |

---

## Configuration

### GL-KEYSTORE-01 — HSM / vault key storage

| Field | Value |
|-------|-------|
| Guideline | Key Storage and Management |
| Related PSS | PSS.PQC.05.01 |
| Look for | Private keys or long-lived secrets only on local disk with weak protection; no HSM/KMS/vault path for production keys |
| Good signal | HSM, cloud KMS, or vault integration for production key material |
| Finding | Prefer hardware-backed or vaulted key storage for production |
| Severity | Medium / High (context: production vs lab) |

### GL-KEYSTORE-02 — Secrets not in environment variable values

| Field | Value |
|-------|-------|
| Guideline | Key Storage and Management (Secret Injection) |
| Related PSS | PSS.PQC.05.01 |
| Look for | Persistent or sensitive key material stored directly in environment variables in production configs |
| Good signal | Env vars hold paths or vault references only; secrets from restricted files or secret managers |
| Finding | Do not put secret key values in environment variables in production |
| Severity | High |

### GL-EXCEPT-01 — Exceptions documented

| Field | Value |
|-------|-------|
| Guideline | Exceptions to this policy |
| Related PSS | (process) |
| Look for | Clear guideline non-compliance with no mention of ProdSec exception / remediation plan |
| Good signal | Documented exception and timeline when required |
| Finding | Non-compliance needs formal Product Security exception and remediation plan |
| Severity | Info (process) |

### GL-POLICY-01 — System-wide crypto-policies

| Field | Value |
|-------|-------|
| Guideline | Cryptography Standard (configuration / agility) |
| Related PSS | PSS.PQC.06.03, PSS.PQC.03.01 |
| Look for | Hardcoded cipher/group/SSH algorithm lists that bypass `/etc/crypto-policies`; no use of system policy where feasible; images that never set PQ-enabling policy |
| Good signal | Defaults via `update-crypto-policies` / crypto-policies (incl. openssh/openssl subpolicies); on RHEL 10.1+ `DEFAULT` already enables PQC; app overrides are intentional and documented |
| Finding | Prefer system-wide crypto-policies for defaults; avoid hardcoding suites that defeat agility |
| Severity | Medium |

Use **GL-POLICY-01** when the issue is bypassing **system crypto-policies**.
Use **GL-AGILITY-01** when keys, parameters, or suites are hardcoded in
application source/config regardless of crypto-policies (broader agility).

### GL-AGILITY-01 — Crypto-agility (no hardcoded keys / params / suites)

**Source:** Cryptography Standard `PSS.PQC.03.01`, `PSS.PQC.00.03` — not a
Guidelines-only invention. Reported here as a design finding.

| Field | Value |
|-------|-------|
| Guideline | Cryptography Standard crypto-agility |
| Related PSS | PSS.PQC.03.01, PSS.PQC.00.03 |
| Look for | Private keys, key material, cryptographic parameters, cipher suites, NamedGroups, JWT `alg`, or KEX/sign algorithm lists **hardcoded in source** or baked into images so algorithm/key-length changes require application-logic rewrites; no config/policy/provider path to change them |
| Good signal | Algorithms and parameters selected via config, crypto-policies, or providers; keys loaded from vault/HSM/files — not literals in code; product can adopt allowlisted PQC/hybrid without significant app rewrites |
| Finding | Design for crypto-agility: do not hardcode keys, cryptographic parameters, or cipher suites into source (`PSS.PQC.03.01` / `PSS.PQC.00.03`) |
| Severity | Medium (High if production keys or long-lived suites are literals in code) |

### GL-LIB-01 — Cryptographic library sourcing

**Source:** Cryptography Standard (`PSS.PQC.01.01`, `PSS.PQC.01.02`) — not a
Guidelines-only invention. Reported here as a design finding so scanners do not
fold library sourcing into allowlist verdicts.

| Field | Value |
|-------|-------|
| Guideline | Cryptography Standard library sourcing (`PSS.PQC.01`) |
| Related PSS | PSS.PQC.01.01, PSS.PQC.01.02 |
| Look for | Custom crypto; static/bundled OpenSSL or language modules without clear PQC/update path; ignoring RHEL system providers when available |
| Good signal | System OpenSSL/NSS/GnuTLS (or approved bundled module with monitored updates); no home-grown crypto |
| Finding | Use approved library consumption models; custom crypto needs Product Security vetting |
| Severity | Medium |

### GL-FIPS-01 — FIPS mode vs allowlisted PQC/hybrids

| Field | Value |
|-------|-------|
| Guideline | Operational FIPS + PQC coexistence (program practice) |
| Related PSS | PSS.PQC.06.03 (FIPS providers), PSS.PQC.04.01 |
| Look for | FIPS mode / FIPS policy enabled together with hybrids or PQC algs that may be non-approved or restricted on the FIPS path |
| Good signal | Documented FIPS-compatible PQC path; explicit review of hybrid availability in FIPS |
| Finding | Quantum_Safe ≠ FIPS-approved — manually review PQC/hybrid usability under FIPS |
| Severity | Medium / High (if production FIPS + assumed hybrid) |

### GL-SSH-01 — Prefer OpenSSH / libssh over legacy SSH stacks

| Field | Value |
|-------|-------|
| Guideline | Product PQC networking practice (SSH) |
| Related PSS | PSS.PQC.04.01, PSS.PQC.06.03 |
| Look for | Paramiko or similar legacy Python SSH as the production SSH path; no OpenSSH/libssh migration plan |
| Good signal | OpenSSH or libssh; algorithms configurable via crypto-policies |
| Finding | Prefer OpenSSH/libssh for PQC-capable SSH; deprecate legacy SSH stacks for production |
| Severity | Medium |

### GL-ADMIN-01 — Control-plane / admin TLS uses PQC or hybrid by default

| Field | Value |
|-------|-------|
| Guideline | Cryptography Standard managed services / admin traffic |
| Related PSS | PSS.PQC.07.01 |
| Look for | API/control-plane/admin TLS still classical-only KEX by default with no hybrid/PQC option |
| Good signal | TLS 1.3 with allowlisted hybrid or pure PQC KEX by default for admin/control-plane |
| Finding | Administrative and control-plane TLS should default to pure PQC or PQ/T hybrid KEX |
| Severity | Medium / High |

---

## Report row shape (for scanner)

```markdown
| Check ID | Location | Evidence | Related PSS | Severity | Notes |
|----------|----------|----------|-------------|----------|-------|
| GL-CHAIN-01 | file:line | … | PSS.PQC.… | High | … |
```

## Maintenance

Refresh when Crypto Standard Guidelines or related `PSS.PQC.*` text changes.
Do not expand the allowlist from this file.
