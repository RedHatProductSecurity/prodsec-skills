---
name: remediation-selection
description: >
  Recommend Cryptography Standard-allowlisted replacements for findings from a
  crypto-allowlist-scan report (Vulnerable_Crypto, UNKNOWN, PQC protocol
  blockers). Requires a scan report or equivalent finding rows; if none exists
  and a codebase is in scope, run crypto-allowlist-scan first. The Primary
  recommendation quotes only Standard or derived-allowlist text, otherwise
  "Manual review of Cryptography Standard required". Branches on pq_capable_ok
  and HNDL in Notes. Use when asked what to replace non-allowlisted crypto
  with, how to move a surface from PQ-Capable to PQ-Ready, or how to remediate
  a scan report. Advisory remediation guidance only, not an RH-SDLC pass/fail
  or compliance certificate.
origin: Alison Becker, Red Hat Product Security; adapted for wider adoption by Kathleen Goeschel, Red Hat Product Security
category: secure_development
subcategory: crypto
---

# Cryptography Allowlist Remediation Selection

`crypto-allowlist-scan` finds gaps. This skill proposes **what to use instead**
from the same derived allowlist. It does not expand the allowlist and does not
re-score findings. Output is **advisory remediation guidance** for engineering
and Product Security discussion, not an RH-SDLC pass/fail result or a
compliance certificate. State that once in the report header.

## Files

| File | Role |
|------|------|
| `reference/approved-algorithms.md` | Derived allowlist (byte-identical copy of the canonical file in `crypto-allowlist-scan`; synced by `scripts/sync-allowlist.sh`) |
| `../crypto-allowlist-scan/reference/guidelines-checks.md` | GL-* checks for *Guidelines follow-ups*; optional, skip the section if the sibling skill is not installed |

Paths are relative to this `SKILL.md`. If `reference/approved-algorithms.md`
is missing, **stop** and tell the user. Never invent Match names from memory.
If the live Cryptography Standard and the derived file disagree, the live
Standard wins; note the mismatch.

## Prerequisite: a scan report

Required input: a `crypto-allowlist-scan` report, or equivalent finding rows
(identifier, use, surface, verdict; include `pq_capable_ok`, HNDL, PSS ID,
and location when the report provides them).

1. Scan report or structured Needs Review rows provided → proceed.
2. No report, but a codebase or path is in scope → run `crypto-allowlist-scan`
   first, emit that report, then continue here.
3. No report and nothing to scan → **stop** and ask for one. Do not invent
   findings.

Keep the scan report and the remediation report as **two documents** unless
the user asks to merge them. A narrow free-text ask ("replace RS256 for JWT")
is acceptable when the user supplies enough context; state assumptions.

## When not to use

Discovery without a scan; RH-SDLC gating; full PSS matrix
(`prodsec-requirements-review`, external); adding algorithms to the allowlist;
declaring official PQ-Capable / PQ-Ready status.

## Selection rules

1. **Primary recommendation** contains **only** algorithm or protocol advice
   that appears in the Cryptography Standard or the derived Match names that
   track it. Prefer use-scoped Match names. Cite the PSS ID.
2. **Never invent Primary text.** No "prefer crypto-policies", "keep classical
   until Ready", wiring steps, FIPS notes or CNSA preferences in Primary; those
   go in **Notes** or **Guidelines follow-ups**.
3. No clear Standard replacement for that use → Primary =
   **`Manual review of Cryptography Standard required`**.
4. **Hybrids (kex):** Primary may name hybrid ML-KEM + classical only because
   the Standard allows it, with an allowlisted `ML-KEM*` as the PQC part. A
   concrete suite ID (`X25519MLKEM768`) is illustration only.
5. **Dual-sign default (sign):** a single non-allowlisted signature on an
   object → Primary = dual-sign the same object with an allowlisted PQC half
   (`ML-DSA`, `SLH-DSA`, `LMS`, or `XMSS`), retaining the classical signature
   for transition interoperability. Cite `PSS.PQC.00.01` and `PSS.PQC.04.01`.
   Do not default to PQC-only replacement and do not recommend composite
   signatures. Verification policy (OR-verify, fail-open) → Notes /
   GL-DUALSIGN-02 / GL-FAILOPEN-01. **Exception:** when the object has no
   co-signature model (a single JWS `alg` field), Primary may be an allowlisted
   PQC sign Match name; say in Notes why dual-sign does not apply.
6. **Optional CNSA:** only when the user asks; then Primary may use CNSA sizes
   (ML-KEM-1024, ML-DSA-87, SHA-384/SHA-512, AES-256). Otherwise CNSA stays in
   Notes.
7. **Composite components:** a scan row whose *Component of* names a cipher
   suite or SSH/JOSE identifier is remediated at the **component** level, and
   Notes name the replacement composite where one exists (e.g. kex `ECDHE`
   from a TLS 1.2 suite → Primary ML-KEM hybrid; Notes: "via TLS 1.3 groups,
   the TLS 1.2 suite itself cannot carry it").
8. **Draft names:** a row whose identifier is `Kyber*`, `Dilithium*` or a
   `*Draft00` hybrid gets Primary = the sized `ML-KEM-*` / `ML-DSA-*` target
   from the allowlist's Draft names table (Kyber768 → ML-KEM-768, Dilithium3
   → ML-DSA-65, and so on). Notes: library or algorithm-ID upgrade; the draft
   is not wire-compatible with FIPS 203 / 204.

### Primary by use

| Use | Primary (Standard / allowlist only) | Typical Notes |
|-----|-------------------------------------|---------------|
| `kex` | **ML-KEM** or sized ML-KEM-*; hybrid ML-KEM + classical where the Standard allows | crypto-policies, suite IDs, `pq_capable_ok` posture, TLS 1.3 requirement |
| `sign` | Single non-allowlisted signature → **dual-sign** with ML-DSA / SLH-DSA / LMS / XMSS (`PSS.PQC.00.01`); otherwise allowlisted PQC sign Match name | OR-verify, tooling, CNSA size, JWS exception |
| `encrypt` | **AES-256-GCM** or **AES-256-CCM** | mode change if AES-256 non-AEAD; key-size change for AES-128 / AES-192 even with AEAD; ChaCha20-Poly1305 is UNKNOWN by design (Needs Evidence) |
| `hash` | **SHA-384**, **SHA-512**, or **SHA-3** | if the row is a component of a MAC/PRF, the change is to that construction |
| `pwhash` | **Argon2** or **PBKDF2** | parameters (iterations, memory) in Notes |
| `kdf` (non-password) | **`Manual review of Cryptography Standard required`** | allowlist silent |
| `mac` | **`Manual review of Cryptography Standard required`** | allowlist silent; point to Standard / ProdSec |
| `protocol` | **TLS 1.3** by default (`PSS.PQC.06.02`) | legacy TLS 1.2 only under crypto-policies where permitted |
| `unknown` | **`Manual review of Cryptography Standard required`** until use is mapped | evidence to collect |

**PQC protocol blocker:** Primary = **TLS 1.3**. Never "stay on TLS 1.2 with
PQC". Pair with allowlisted ML-KEM / hybrid KEX in Primary only when stating
the Standard-allowed KEX; otherwise KEX detail goes in Notes.

### Where each finding lands

| Scan row | Table |
|----------|-------|
| `Vulnerable_Crypto` with `pq_capable_ok` `yes` / `no` / `n/a` | **Remediation Recommendations** |
| PQC protocol blocker | **Remediation Recommendations** (once, even if it also has a protocol row) |
| `UNKNOWN` from the silence rule (`mac`, `kdf`) or unparseable | **Remediation Recommendations** with Primary `Manual review …` |
| `UNKNOWN` symmetric needing PSS.PQC.02.01 judgment (ChaCha20-Poly1305, AES-256-CBC) | **Needs Evidence** with provisional target AES-256-GCM / AES-256-CCM; ChaCha20-Poly1305 is UNKNOWN by design and engineers confirm it in manual review; review may accept current use |
| `Vulnerable_Crypto` with `pq_capable_ok: inconclusive`, surface `unmapped`, use `unknown` | **Needs Evidence** |
| `Quantum_Safe` | skip unless the user asks how to reach PQ-Ready |

Each finding appears in exactly one table.

### Posture by `pq_capable_ok` (Notes only)

| Value | Notes |
|-------|-------|
| `yes` | Cite the existing PQ option; classical may remain for interop while PQ stays configurable; plan default → PQ-Ready |
| `no` | Add a configurable allowlisted PQ/hybrid path; classical-only is not an acceptable end state |
| `inconclusive` | Needs Evidence; provisional target may name a Match name |
| `n/a` | Use-based Match name only |

### Ordering

Carry the scan's **Priority** (P1 → P4) into the remediation table and sort by
it. Within a priority, HNDL Highest before High before Low; protocol blockers
before algorithm swaps.

## Process

1. Satisfy the prerequisite.
2. Load `reference/approved-algorithms.md`; record Version and As-of.
3. Collect rows from the scan: Needs Review (`Vulnerable_Crypto`, `UNKNOWN`),
   PQC protocol blockers, optionally Guidelines findings. Skip `Quantum_Safe`.
4. For each row: confirm use, surface, `pq_capable_ok`, HNDL, Priority; set
   Primary per the rules above; place it in the right table; put posture,
   CNSA, FIPS, crypto-policies and wiring in Notes; cite PSS IDs.
5. Map GL-* hits to remediation actions in *Guidelines follow-ups*.
6. Emit the report below. Keep the scan report separate.

### How to compute Summary counts

- **Remediation Recommendations:** rows in that table.
- **Needs Evidence:** rows in that table.
- **PQC protocol blockers addressed:** blockers that received a recommendation;
  if the blocker also had a protocol row, count the row once under Remediation
  Recommendations.

## Report template

```markdown
## Crypto allowlist remediation selection: <project or path>

- **Allowlist:** approved-algorithms.md v<version> (as of <date>)
- **Source scan:** <link, file, or "pasted findings" + date>
- **CNSA notes:** none | included (preference only; does not change the allowlist)

**How to read this report:** **Primary recommendation** is only Cryptography
Standard / derived-allowlist text. If none applies:
`Manual review of Cryptography Standard required`. Implementation detail,
`pq_capable_ok` posture, and guidelines go in Notes / Guidelines follow-ups.
PQ-Capable / PQ-Ready are program labels from the scan, not official product
designations. This report is advisory and is not an RH-SDLC pass/fail result
or a compliance certificate.

### Summary

| Metric | Count |
|--------|-------|
| Remediation Recommendations | N |
| Needs Evidence | N |
| PQC protocol blockers addressed | N |

### Remediation Recommendations

| Pri | Location | Use | Surface | Current | Verdict / pq_capable_ok | HNDL | Primary recommendation | PSS ID | Notes |
|-----|----------|-----|---------|---------|-------------------------|------|------------------------|--------|-------|
| P1 | file:line | protocol | TLS (client) | TLS 1.2 (exclusive pin) | Vulnerable_Crypto / n/a | High | TLS 1.3 (by default) | PSS.PQC.06.02 | PQC protocol blocker; after TLS 1.3, pair with allowlisted ML-KEM hybrid group |
| P2 | file:line | kex | TLS KEX | X25519 | Vulnerable_Crypto / yes | High | Hybrid ML-KEM + classical KEX (ML-KEM-768) | PSS.PQC.04.01, .00.01 | PQ option X25519MLKEM768 already configurable at file:line; prefer it first for PQ-Ready |
| P2 | file:line | kex | SSH KEX | sntrup761x25519-sha512 | Vulnerable_Crypto / yes | High | Hybrid ML-KEM + classical KEX | PSS.PQC.04.01, .00.01 | mlkem768x25519-sha256 already default on surface; drop or deprioritize sntrup |
| P2 | file:line | kex | Internal RPC (liboqs pilot) | Kyber768 | Vulnerable_Crypto / no | High | ML-KEM-768 | PSS.PQC.04.01 | draft name; upgrade liboqs and switch algorithm ID; draft Kyber is not wire-compatible with FIPS 203 |
| P3 | file:line | sign | Artifact signing | RSA-only | Vulnerable_Crypto / no | none | Dual-sign with ML-DSA (retain classical) | PSS.PQC.00.01, .04.01 | OR-verify during transition (GL-DUALSIGN-02); SLH-DSA/LMS/XMSS if use fits; ML-DSA-87 if CNSA |
| P3 | file:line | sign | JWT / token | ES384 | Vulnerable_Crypto / no | none | ML-DSA | PSS.PQC.04.01 | single JWS `alg`, no co-signature model, so dual-sign exception applies; JOSE PQC alg registration status in Notes |
| P4 | file:line | mac | JWT / token | HS256 | UNKNOWN / n/a | Low | Manual review of Cryptography Standard required | — | allowlist silent for mac; underlying SHA-256 hash row fails (only SHA-384 / SHA-512 / SHA-3 pass) |

### Needs Evidence

| Pri | Location | Why | What to collect | Provisional target (if evidence confirms) |
|-----|----------|-----|-----------------|---------------------------------------------|
| P3 | file:line | `UNKNOWN` 256-bit AEAD (ChaCha20-Poly1305), PSS.PQC.02.01 judgment; UNKNOWN by design | Key size; engineer confirmation of the AEAD use | AES-256-GCM |
| P3 | file:line | `pq_capable_ok: inconclusive`; surface `unmapped` | Map surface and PQ wiring | ML-KEM hybrid once mapped |

### Guidelines follow-ups

| Check ID | Remediation action | Related PSS |
|----------|--------------------|-------------|
| GL-POLICY-01 | Remove hardcoded suites/groups; let crypto-policies set defaults | PSS.PQC.06.03 |
| GL-AGILITY-01 | Move keys / params / suites from source into config or policy | PSS.PQC.03.01 |
| GL-FAILOPEN-01 | Fail open for unknown PQC signature formats when classical validates | PSS.PQC.00.09 |

### Recommended next steps

1. Implement P1 and P2 rows first (protocol blockers, HNDL Highest/High).
2. `pq_capable_ok: yes` → keep PQ option, plan default toward PQ-Ready.
3. `pq_capable_ok: no` → add an allowlisted PQ/hybrid path before leaving classical.
4. Resolve Needs Evidence rows, then re-run selection.
5. Re-run `crypto-allowlist-scan` after changes.
```

## Out of scope

Editing allowlist Match names (Standard change only); key lifecycle, CBOM, or
exception workflow ownership; guaranteeing library support for a given hybrid
string on every platform.

## Related skills

| Skill | Relationship |
|-------|--------------|
| `crypto-allowlist-scan` (this repo) | Produces the input report |
| `prodsec-requirements-review` (external, Red Hat skills library; may not be installed) | Full PSS matrix |

## Anti-patterns

- Non-Standard advice in **Primary** (crypto-policies, slogans, wiring steps,
  "keep classical")
- Guessing a Primary when no Standard Match name applies instead of writing
  `Manual review of Cryptography Standard required`
- Remediating with no scan report and no scan run
- Recommending algorithms outside the derived allowlist, or expanding it "for
  this product"
- PQC-only replacement or composite signatures as the default for a single
  non-allowlisted signature; dual-sign is the default
- Recommending PQC on TLS 1.2
- Assuming `pq_capable_ok: yes` without a cited PQ option from the scan
- Putting a finding in both tables, or inventing HNDL values (valid: Highest,
  High, Low, none)
- Equating allowlisted with FIPS-approved, or presenting PQ-Capable / PQ-Ready
  as official designations
