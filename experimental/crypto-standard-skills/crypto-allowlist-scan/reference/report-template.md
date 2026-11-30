# Scan report template

**Status:** Output format for `crypto-allowlist-scan`
**Version:** 2.0.1

Emit the Markdown report below. Optionally also emit the JSON sidecar
(bottom) when the user asks for machine-readable output or when the scan will
be re-run for comparison.

## Counting rules

- **A finding** is one unique `(normalized identifier, use, surface)` triple.
  Repeated occurrences of the same triple collapse into one row with an
  **Occurrences** count and a primary `file:line` plus `(+N more)`.
- A composite identifier (cipher suite, SSH KEX name, JWS alg) yields one
  finding **per component**.
- **Total findings** = `Quantum_Safe` + `Vulnerable_Crypto` + `UNKNOWN` rows.
  Do not count guidelines findings, surfaces, HNDL flags, dual-sign classical
  co-signatures, or `non-security` rows.
- A PQC protocol blocker that is also a scored `protocol` row counts once.
- **Priority** (P1 highest) is assigned per finding from the triage table in
  the skill; it appears as a column in Needs Review tables.

## Markdown template

```markdown
## Crypto allowlist scan: <project or path>

- **Allowlist:** approved-algorithms.md v<version> (as of <date>)
- **Evidence patterns:** evidence-patterns.md v<version>
- **Scope:** <paths scanned>; excluded: <dirs>; test code: excluded from verdicts
- **Policy:** Cryptography Standard (PSS.PQC); Crypto Standard Guidelines
- **CNSA notes:** none | included (optional; does not change verdicts)
- **PQ maturity (overall, optional):** Not evident | PQ-Capable | PQ-Ready | Mixed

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
| Total findings (unique identifier × use × surface) | N |
| Quantum_Safe | N |
| Vulnerable_Crypto | N |
| UNKNOWN | N |
| Needs Review (Vulnerable_Crypto + UNKNOWN) | N |
| P1 / P2 / P3 / P4 | N / N / N / N |
| PQC protocol blockers (TLS 1.3 unavailable) | N |
| Dual-signed objects with PQC present | N |
| Guidelines / design findings | N |
| Surfaces observed | N |
| Non-security hash uses (not scored) | N |

### PQ maturity by surface

Only surfaces observed in this scan. Other surfaces may exist.

| Surface | PQ maturity | Default | Also offered | Evidence |
|---------|-------------|---------|--------------|----------|
| e.g. TLS KEX | PQ-Capable | X25519 | X25519MLKEM768 | file:line |

### PQC protocol blockers

| Location | Evidence | PSS ID | Migration |
|----------|----------|--------|-----------|
| file:line | `MaxVersion: tls.VersionTLS12` (ceiling) | PSS.PQC.06.02 | Allow TLS 1.3; enable allowlisted hybrid KEX |

### Needs Review

All rows below carry `requires_manual_review_for_compliance`.

#### Vulnerable_Crypto

| Pri | Location | Occ | Use | Surface | Identifier | Component of | PSS ID | HNDL | pq_capable_ok | Notes |
|-----|----------|-----|-----|---------|------------|--------------|--------|------|---------------|-------|
| P2 | file:line (+3) | 4 | kex | TLS KEX | X25519 | — | PSS.PQC.04.01 | High | yes | PQ option X25519MLKEM768 configurable at file:line; prefer defaulting PQ for PQ-Ready |
| P2 | file:line | 1 | kex | SSH KEX | sntrup761x25519-sha512 | — | PSS.PQC.04.01 | High | yes | NTRU Prime not on Standard; mlkem768x25519-sha256 offered on same surface |
| P2 | file:line | 1 | kex | Internal RPC (liboqs pilot) | Kyber768 | — | PSS.PQC.04.01 | High | no | draft name; replace with ML-KEM-768; not wire-compatible with FIPS 203, so library upgrade not rename |
| P4 | file:line | 1 | sign | TLS auth | RSA | TLS_ECDHE_RSA_WITH_AES_256_GCM_SHA384 | PSS.PQC.04.01 | Low | no | cipher-suite auth component |

#### UNKNOWN

| Pri | Location | Occ | Use | Surface | Identifier | PSS ID | HNDL | Notes |
|-----|----------|-----|-----|---------|------------|--------|------|-------|
| P3 | file:line | 2 | mac | JWT | HS256 | — | Low | allowlist silent for use: mac; underlying hash SHA-256 reported under hash |
| P3 | file:line | 1 | encrypt | data at rest | ChaCha20-Poly1305 | PSS.PQC.02.01 | Highest | 256-bit AEAD, not AES-256; UNKNOWN by design, engineers confirm in manual review |
| P3 | file:line | 1 | encrypt | data at rest | AES-256-CBC | PSS.PQC.02.01 | Highest | AES-256 without AEAD mode |

### Dual-signed objects (PQC present)

| Location / object | Signature algorithms | Allowlisted PQC | Notes |
|-------------------|----------------------|-----------------|-------|
| … | RSA + ML-DSA-65 | ML-DSA-65 | classical co-signature not listed under Vulnerable_Crypto |

### Quantum_Safe

| Location | Occ | Use | Surface | Identifier | Component of | PSS ID | Matched part |
|----------|-----|-----|---------|------------|--------------|--------|--------------|
| file:line | 1 | kex | TLS KEX | X25519MLKEM768 | — | PSS.PQC.04.01 | ML-KEM-768 |
| file:line | 1 | encrypt | TLS record | AES-256-GCM | TLS_ECDHE_RSA_WITH_AES_256_GCM_SHA384 | PSS.PQC.02.01 | AES-256-GCM |

### Non-security hash uses (not scored)

| Location | Occ | Identifier | Why non-security |
|----------|-----|------------|------------------|
| file:line | 12 | SHA-256 | content-addressed cache key |

### Guidelines / design findings

| Check ID | Location | Evidence | Related PSS | Severity | Notes |
|----------|----------|----------|-------------|----------|-------|
| GL-POLICY-01 | file:line | hardcoded cipher list bypasses crypto-policies | PSS.PQC.06.03 | Medium | |

### Recommended next steps

1. Run `remediation-selection` on this report.
2. Clear PQC protocol blockers (allow TLS 1.3).
3. Work Needs Review rows by priority; use `pq_capable_ok` to decide whether classical may remain.
4. Move PQ-Capable surfaces toward PQ-Ready defaults (incl. via crypto-policies).
5. Resolve guidelines hits.
6. Resolve UNKNOWN rows; confirm Standard position on silent uses (mac, kdf).
7. Re-scan after changes and diff against the JSON sidecar.
```

## JSON sidecar (optional)

Write `crypto-allowlist-scan.json` next to the report when requested. Field
names mirror the Markdown columns so the two never drift.

```json
{
  "schema_version": "1.0",
  "skill": "crypto-allowlist-scan",
  "allowlist_version": "3.0.0",
  "allowlist_as_of": "2026-10-07",
  "target": "<project or path>",
  "scanned_at": "<ISO-8601>",
  "scope": { "paths": ["."], "excluded": ["vendor", "node_modules"], "tests_excluded": true },
  "summary": {
    "total_findings": 0, "quantum_safe": 0, "vulnerable_crypto": 0, "unknown": 0,
    "needs_review": 0, "priority": { "P1": 0, "P2": 0, "P3": 0, "P4": 0 },
    "pqc_protocol_blockers": 0, "dual_signed_objects": 0,
    "guidelines_findings": 0, "surfaces_observed": 0, "non_security_hash_uses": 0
  },
  "pq_maturity_overall": "Not evident | PQ-Capable | PQ-Ready | Mixed | null",
  "surfaces": [
    { "surface": "TLS KEX", "maturity": "PQ-Capable", "default": "X25519", "also_offered": ["X25519MLKEM768"], "evidence": ["file:line"] }
  ],
  "findings": [
    {
      "id": "F-001",
      "verdict": "Vulnerable_Crypto",
      "priority": "P2",
      "identifier": "X25519",
      "normalized": "X25519",
      "component_of": null,
      "use": "kex",
      "surface": "TLS KEX",
      "locations": ["file:line"],
      "occurrences": 1,
      "pss_ids": ["PSS.PQC.04.01"],
      "hndl": "High",
      "pq_capable_ok": "yes",
      "requires_manual_review_for_compliance": true,
      "matched_parts": [],
      "notes": "…"
    }
  ],
  "protocol_blockers": [
    { "location": "file:line", "evidence": "MaxVersion: tls.VersionTLS12", "pss_id": "PSS.PQC.06.02", "finding_id": "F-00N" }
  ],
  "dual_signed": [
    { "object": "…", "algorithms": ["RSA", "ML-DSA-65"], "allowlisted_pqc": ["ML-DSA-65"], "location": "file:line" }
  ],
  "guidelines": [
    { "check_id": "GL-POLICY-01", "location": "file:line", "evidence": "…", "related_pss": ["PSS.PQC.06.03"], "severity": "Medium", "notes": "…" }
  ],
  "non_security_hash": [
    { "identifier": "SHA-256", "locations": ["file:line"], "occurrences": 12, "reason": "content-addressed cache key" }
  ]
}
```

Enumerations: `verdict` ∈ `Quantum_Safe | Vulnerable_Crypto | UNKNOWN`;
`priority` ∈ `P1..P4`; `use` ∈ `kex | sign | encrypt | hash | mac | kdf | pwhash | protocol | unknown`;
`hndl` ∈ `Highest | High | Low | none`; `pq_capable_ok` ∈ `yes | no | inconclusive | n/a`.

To diff two scans, compare `findings[]` keyed on
`(normalized, use, surface)`.
