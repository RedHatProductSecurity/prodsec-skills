---
name: crypto-allowlist-scan
description: >
  Inventory cryptographic usage in a repo (algorithm IDs, config keys, policy
  defaults, call sites, dependencies) and score it against the Red Hat Product
  Security Cryptography Standard allowlist (PSS.PQC) using use-scoped
  parse-and-match. Classifies cryptographic use (kex, sign, encrypt, hash, mac,
  kdf, pwhash, protocol), decomposes cipher suites and SSH/JOSE identifiers
  into components, applies Harvest-Now-Decrypt-Later (HNDL) priority, infers
  PQ-Capable / PQ-Ready maturity per observed surface, and flags forced TLS 1.2
  as a PQC protocol blocker. Use when asked to check Cryptography Standard
  allowlist conformance, scan for approved algorithms, or assess whether a
  product uses only allowlisted cryptography. Advisory only, not an RH-SDLC
  pass/fail or compliance certificate.
origin: Alison Becker, Red Hat Product Security; adapted for wider adoption by Kathleen Goeschel, Red Hat Product Security
category: secure_development
subcategory: crypto
---

# Cryptography Allowlist Scan

Compare discovered cryptographic usage against the allowlist derived from the
Product Security Cryptography Standard. Output is **advisory scan input** for
engineering and Product Security discussion. It is **not** an RH-SDLC pass/fail
result, a compliance certificate, or an official PQ-Capable / PQ-Ready product
designation. That framing appears once in the report header; do not repeat it
per finding.

> **For non-Red Hat users.** This skill ships with an allowlist derived from
> the Red Hat Cryptography Standard (PSS.PQC), which aligns with NIST FIPS
> 203/204/205 and CNSA 2.0. The scoring methodology is policy-agnostic —
> organizations can adapt `reference/approved-algorithms.md` to their own
> cryptography policies. Only the allowlist file determines what passes.

## Files

| File | Role |
|------|------|
| `reference/approved-algorithms.md` | **Normative for this skill.** Derived allowlist, aliases, composite-identifier decomposition, verdict rules per use |
| `reference/evidence-patterns.md` | Search recipes, scope defaults, per-ecosystem cheat sheet, TLS floor-vs-ceiling table |
| `reference/guidelines-checks.md` | Optional design / configuration checks (GL-*), reported separately from verdicts |
| `reference/report-template.md` | Report layout, counting rules, optional JSON sidecar |
| `examples/` | Synthetic fixture repo and its expected report; use it to sanity-check rule changes |

Paths are relative to this `SKILL.md`. If `approved-algorithms.md` is missing,
**stop** and tell the user. Never invent allowlist entries from memory.

## Policy sources

| Source | Role |
|--------|------|
| [Cryptography Standard](https://prodsec.pages.redhat.com/prodsec-docs/policies/cryptography-standard/) (`PSS.PQC.*`) | Normative allowlist and requirement IDs; **wins** over the derived file on any disagreement (note the mismatch in the report) |
| [Crypto Standard Guidelines](https://gitlab.cee.redhat.com/product-security/security-architecture-guidelines/-/blob/main/Guidelines/Technologies/Crypto_Standard_Guidelines.md) | Implementation guidance; never expands the allowlist |

PSS.PQC requirement IDs map to public standards:

| PSS.PQC ID | NIST / public equivalent |
|------------|--------------------------|
| PSS.PQC.00.01 | CNSA 2.0 suite (ML-KEM-1024, ML-DSA-87, SHA-384+, AES-256) |
| PSS.PQC.02.01 | NIST SP 800-38D (AES-256 + AEAD mandatory) |
| PSS.PQC.03.01 | Crypto agility (don't hardcode algorithms) |
| PSS.PQC.04.01 | FIPS 203/204/205 PQC deployment |
| PSS.PQC.06.01 | FIPS 180-4 / FIPS 202 (SHA-384+, SHA-3; Argon2 / PBKDF2 for passwords) |
| PSS.PQC.06.02 | RFC 8446 (TLS 1.3 by default) |
| PSS.PQC.06.03 | System crypto-policies / FIPS provider |

## When to use / not use

**Use for:** allowlist conformance of a repo, image, or config set; deciding
whether observed algorithms are on the allowlist; building a PQ maturity view
of observed surfaces.

**Do not use for:** RH-SDLC gating; a full PSS requirements matrix (use
`prodsec-requirements-review` if available); choosing replacements (use
`remediation-selection`); CBOM generation (`PSS.PQC.08.*`); FIPS/CMVP audits;
exception approval workflows.

## Verdicts

| Verdict | Meaning |
|---------|---------|
| `Quantum_Safe` | Identifier (or component) matches an allowlist Match name **for its use**. Means "on the allowlist", not a cryptographic proof and not FIPS approval |
| `Vulnerable_Crypto` | No match for its use, and the allowlist **has rows** for that use (fail by omission) |
| `UNKNOWN` | Unparseable; use undeterminable; allowlist **silent** for that use (`mac`, non-password `kdf`); or symmetric cases needing PSS.PQC.02.01 judgment (non-AES-256 256-bit AEAD, AES-256 without AEAD) |

Every `Vulnerable_Crypto` and `UNKNOWN` row carries
`requires_manual_review_for_compliance`. State that once in the Needs Review
header rather than in each Notes cell.

**`pq_capable_ok`** (field on `Vulnerable_Crypto` rows; never changes the verdict):

| Value | Set when | Meaning for developers |
|-------|----------|------------------------|
| `yes` | An allowlisted PQ/hybrid option is **confirmed configurable on the same surface** (cite file:line) | Classical may remain for interop while PQ stays configurable; plan to default PQ |
| `no` | No allowlisted PQ option on that surface | Not acceptable as an end state; add a configurable allowlisted path |
| `inconclusive` | Cannot tell | Do not assume PQ-Capable; investigate wiring |
| `n/a` | Not a classical-asymmetric finding (symmetric, hash, mac, protocol) | Field does not apply |

## Cryptographic use

Classify **before** matching; the use selects which allowlist rows apply.

| Use | Evidence | Allowlist rows? |
|-----|----------|-----------------|
| `kex` | TLS groups / `CurvePreferences`, ECDH/X25519/ML-KEM APIs, KEM encapsulate, asymmetric key transport or wrap (RSA-OAEP, JWE `alg`), IKE DH group | yes |
| `sign` | sign/verify, cert/CSR/artifact signing, JWS `alg` (`RS*`/`PS*`/`ES*`/`EdDSA`), SSH host key algs, TLS suite auth component | yes |
| `encrypt` | AEAD seal/open, cipher-suite enc component, JWE `enc`, disk/db encryption | yes |
| `hash` | **security-relevant** digest: signature hash, cert fingerprint used for trust, integrity with a trust decision, HMAC/KDF input hash | yes |
| `pwhash` | password hashing / stretching (Argon2, PBKDF2, bcrypt, scrypt) | yes |
| `kdf` | non-password key derivation (HKDF, TLS exporters, SP 800-108) | **no** → `UNKNOWN` |
| `mac` | HMAC, CMAC, GMAC, Poly1305 standalone, JWT `HS*` | **no** → `UNKNOWN` |
| `protocol` | TLS version pins | yes (`TLS-1.3`) |
| `non-security` | content addressing, cache keys, dedup, git object IDs, checksums with no trust decision | **not scored**; listed separately |
| `unknown` | crypto-like but role cannot be determined | → `UNKNOWN` |

Prefer call-site and config-key evidence over the algorithm name alone. A
library import with no call site is `unknown` until a use is found.

## Scoring rule (use-scoped parse-and-match)

The full procedure, composite shapes, aliases and per-use tables live in
`reference/approved-algorithms.md`. The essentials:

1. **Decompose** composite identifiers into components, each with its own use,
   and score each component as its own finding:
   - TLS 1.2 suite `TLS_ECDHE_RSA_WITH_AES_256_GCM_SHA384` → kex `ECDHE`
     (`Vulnerable_Crypto`), sign `RSA` (`Vulnerable_Crypto`), encrypt
     `AES-256-GCM` (`Quantum_Safe`). The suite is **not** Quantum_Safe because
     it contains AES-256-GCM.
   - TLS 1.3 suites carry encrypt only; KEX comes from the groups config.
   - SSH `mlkem768x25519-sha256` → kex (`Quantum_Safe`); the trailing hash is
     part of the construction, not a separate verdict.
   - JWS `ES384` → sign ECDSA (`Vulnerable_Crypto`); `SHA-384` inside it does
     not rescue it.
2. **Parse** each component into parts and **normalize** via Aliases.
3. **Match only within the component's use.** Hash, mode and size tokens never
   satisfy a `kex` or `sign` match.
4. **Hybrid rule (kex/sign):** any part that normalizes to an allowlisted PQC
   family (`ML-KEM*`, `ML-DSA*`, `SLH-DSA`, `LMS`, `XMSS`) → `Quantum_Safe`;
   classical parts alongside do not fail it. `X25519MLKEM768` passes.
   `sntrup761x25519-sha512` fails: NTRU Prime is not on the Standard.
   Draft names (`Kyber*`, `Dilithium*`, `X25519Kyber768Draft00`) are not
   aliases and do not satisfy this rule: `Vulnerable_Crypto` with note
   `draft name; replace with ML-KEM-* / ML-DSA-*` (allowlist → Draft names).
5. **Symmetric rule:** `Quantum_Safe` only when AES-256 **and** an AEAD mode
   (GCM/CCM) are named in the same identifier or adjacent context. `GCM` alone
   is a mode token, not a match. AES-128 / AES-192 → `Vulnerable_Crypto` in
   any mode, AEAD included; ChaCha20-Poly1305 and AES-256-CBC → `UNKNOWN`
   (manual review by design, PSS.PQC.02.01).
6. **Silence rule:** no allowlist rows for the use → `UNKNOWN` with note
   `allowlist silent for use: <use>`.
7. **Preference lists** (`X25519MLKEM768:X25519`, comma-separated KEX lists)
   are scored **per entry**, never merged.
8. Record matched part(s), component parent, and occurrences on each finding.

## Dual signatures (`use: sign`)

When the **same object** carries more than one signature and at least one is
allowlisted: report it under *Dual-signed objects*, verdict `Quantum_Safe` via
the PQC signature, and do **not** list the classical co-signature under
`Vulnerable_Crypto`. One non-allowlisted signature → `Vulnerable_Crypto`.
Several signatures, none allowlisted → `Vulnerable_Crypto` (list all).

Dual-sign evidence: multiple signature blobs on one artifact, dual-sign APIs
or config binding both algorithms to one object, documented either/both
verification on one payload. A config offering RSA **or** ML-DSA as
alternatives for different objects is a preference list, not dual-sign.
Verification-policy detail (OR vs AND, fail-open) is a guidelines finding
(GL-DUALSIGN-02, GL-FAILOPEN-01).

## PQ maturity (per observed surface)

Informal program labels inferred from this scan. Build the table only from
surfaces that appear in evidence; omit unobserved surfaces and include the
note "Only surfaces observed in this scan. Other surfaces may exist."

| Level | Evidence |
|-------|----------|
| **PQ-Ready** | Allowlisted PQC/hybrid (or dual-sign with PQC) is the **effective default** on the surface, including via system crypto-policies |
| **PQ-Capable** | Allowlisted PQC/hybrid is offered or configurable; classical is default or a peer option |
| **Not evident** | No allowlisted PQC wired into product paths; a PQC-capable dependency with no wiring is still Not evident |
| **N/A** | Surface is not PQC-asymmetric relevant (symmetric-only, hash) |

A TLS surface with a PQC protocol blocker is capped below PQ-Ready. Prefer the
effective default after crypto-policies over README claims. Maturity never
changes a verdict. Optional overall label: the lowest among observed asymmetric
surfaces, or **Mixed**.

Surface hint map: TLS groups / version pins → *TLS KEX*; OpenSSH / libssh algs
→ *SSH KEX* or *SSH auth*; IKE proposals → *IPsec*; JWS/JWE → *JWT / token*;
release / RPM / container signing → *Artifact signing*; CA issuance → *Cert
issuance*; LMS/XMSS / secure boot → *Boot / firmware*; unclear → `unmapped`
(not the same as verdict `UNKNOWN`).

## HNDL and priority

Harvest-Now-Decrypt-Later: ciphertext captured today is decrypted once a
cryptographically relevant quantum computer exists. Record `HNDL` on every
finding:

| HNDL | Data |
|------|------|
| **Highest** | Long-lived secrets, key vaults, CA keys, encrypted databases and backups, archives with >10-year confidentiality |
| **High** | Data in transit under classical-only KEX that a passive observer can capture |
| **Low** | Ephemeral tokens, session keys, short-lived codes |
| **none** | Not confidentiality-relevant (signatures, hashes, protocol pins) |

Assign **Priority** per finding (column in Needs Review tables):

| Priority | Condition |
|----------|-----------|
| **P1** | `Vulnerable_Crypto` with HNDL Highest; or PQC protocol blocker on a surface with HNDL Highest/High |
| **P2** | `Vulnerable_Crypto` with HNDL High; other PQC protocol blockers |
| **P3** | Other `Vulnerable_Crypto`; `UNKNOWN` with HNDL Highest/High |
| **P4** | Other `UNKNOWN`; guidelines findings |

`Quantum_Safe` rows get no priority.

## TLS 1.2 as PQC protocol blocker

TLS 1.2 has no standardized PQC key exchange. Config that makes TLS 1.3
**unavailable** is a protocol-level blocker (`PSS.PQC.06.02`) even when the
library supports PQC. Report it in *PQC protocol blockers* **and** as a
`protocol` finding (`Vulnerable_Crypto`), counted once.

**Floor vs ceiling matters.** `MinVersion: tls.VersionTLS12`,
`ssl_protocols TLSv1.2 TLSv1.3`, and `--tls-min-version` are **floors**: TLS 1.3
still negotiates and they are **not** blockers. Blockers are ceilings or
exclusive pins: `MaxVersion: tls.VersionTLS12`, `ssl.PROTOCOL_TLSv1_2`,
`ssl_protocols TLSv1.2;` (without 1.3), `SSLProtocol -all +TLSv1.2`,
`maximum_version = TLSv1_2`, `-no_tls1_3`. The full table is in
`reference/evidence-patterns.md`.

TLS 1.2 offered **alongside** a TLS 1.3 default for legacy clients is not a
blocker; note it under crypto-policies / legacy negotiation.

Migration path: TLS 1.3 with an allowlisted hybrid or pure PQC group
(`X25519MLKEM768` on OpenSSL 3.5+, Go 1.24+, RHEL 10.1+ `DEFAULT` policy).

## Special-case rules

Scoring is identical for every protocol; there are no per-protocol chapters.
Only these extras apply:

| Rule | Where |
|------|-------|
| TLS 1.3 unavailable | PQC protocol blocker (above) |
| Dual-sign vs preference list | Dual signatures (above) |
| System crypto-policies | Below |
| FIPS mode with PQC/hybrids | Below |

**System-wide crypto-policies (`PSS.PQC.06.03`, `PSS.PQC.03.01`).** Inventory
`update-crypto-policies`, `/etc/crypto-policies/`, `CRYPTO_POLICY`, subpolicies,
image bake vs runtime policy, and app code that hardcodes suites/groups and
bypasses system policy. On RHEL 10.1+ `DEFAULT` enables PQC hybrids. Score
algorithm names in policy with the normal rule. Hardcoded lists that defeat
system policy → **GL-POLICY-01**; hardcoded keys/params/suites in source →
**GL-AGILITY-01**. For maturity, use the effective default after policy.

**FIPS mode with PQC/hybrids.** When `fips=1`, the `FIPS` policy, or FIPS
providers appear together with PQC/hybrid algorithms, keep the allowlist
verdicts and add **GL-FIPS-01**: `Quantum_Safe` does not mean FIPS-approved;
some hybrids are restricted or flagged on the FIPS path. Do not turn the scan
into a CMVP audit.

Library sourcing (**GL-LIB-01**, Standard-backed `PSS.PQC.01.*`) and SSH stack
choice (**GL-SSH-01**) are design findings, not scoring rules.

## Process

1. **Load.** Read `reference/approved-algorithms.md` and record its Version
   and As-of date for the report header. Note the PSS IDs it cites.
2. **Set scope.** Apply the scope defaults in `reference/evidence-patterns.md`
   (exclude vendored and generated code; exclude test code from verdict tables;
   treat docs as claims). State scope in the report header.
3. **Inventory by evidence class** using pattern sets A–E in
   `reference/evidence-patterns.md`, always case-insensitive. Classes:
   algorithm identifiers, config keys that hold algorithms, policy/platform
   defaults, call sites, dependency manifests (leads only). Use the
   per-ecosystem cheat sheet to map hits to use and surface. Semgrep/OpenGrep
   with an existing ruleset is optional; do not author one-off rules each run.
4. **Score each hit.** Classify use → map surface → decompose composites →
   parse and normalize → use-scoped match → verdict. Then: cite PSS ID; note
   hardcoded vs configurable (`PSS.PQC.03.01`); assign HNDL and Priority; set
   `pq_capable_ok` on `Vulnerable_Crypto`; apply special-case rules; record
   matched parts, component parent, occurrences.
5. **Dedupe.** Collapse identical `(normalized identifier, use, surface)`
   triples into one row with an occurrence count (counting rules in
   `reference/report-template.md`).
6. **Roll up PQ maturity** for observed surfaces only.
7. **Guidelines checks** (optional). Evaluate `reference/guidelines-checks.md`
   items where evidence exists; report under *Guidelines / design findings*.
8. **Emit** the report using `reference/report-template.md`. Produce the JSON
   sidecar when asked or when re-scans are expected.

## Related skills

| Skill | Relationship |
|-------|--------------|
| `remediation-selection` (this repo) | Recommends allowlisted replacements from this report |
| `prodsec-requirements-review` (external, Red Hat skills library; may not be installed) | Full PSS requirement matrix |
| `pqc-scanning-methodology` (external) | Quantum-risk taxonomy; different question, not a substitute |
| `semgrep-rule-creator` (external) | Only when no fixed ruleset covers a needed pattern |

## Anti-patterns

- Letting a hash, mode or size token (`SHA384`, `GCM`, `768`) satisfy a kex or
  sign match, or scoring a whole TLS 1.2 cipher suite as `Quantum_Safe` because
  it names AES-256-GCM
- Requiring **every** parsed part to be allowlisted (rejects valid hybrids)
- Treating `MinVersion: tls.VersionTLS12` or any other TLS **floor** as a PQC
  blocker
- Maintaining or citing a banlist; the only rule is allowlist membership per use
- Scoring non-security hashing (content addressing, cache keys) as
  `Vulnerable_Crypto`
- Emitting `Vulnerable_Crypto` where the allowlist is silent for the use
  (`mac`, non-password `kdf`); those are `UNKNOWN`
- Merging a preference list into one string before matching
- Listing a classical co-signature under `Vulnerable_Crypto` when the same
  object is dual-signed with allowlisted PQC
- Setting `pq_capable_ok: yes` without citing a PQ option on the **same**
  surface, or when evidence is inconclusive
- Labelling a product PQ-Ready while an observed asymmetric surface is
  classical-default, or treating "library supports PQC" as PQ-Capable without
  product wiring
- Ignoring crypto-policies when inferring defaults, or assuming allowlisted
  hybrids are usable in FIPS mode without GL-FIPS-01
- Counting occurrences as findings, or counting a protocol blocker twice
- Dumping `UNKNOWN` rows without saying what blocked parsing or matching
- Inventing allowlist entries, or proceeding without `approved-algorithms.md`
