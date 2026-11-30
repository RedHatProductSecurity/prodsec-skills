# Evidence patterns (search recipes)

**Status:** Inventory helpers for `crypto-allowlist-scan`
**Version:** 1.1.0
**As of:** 2026-10-07

These patterns find **candidates**. Every hit is then scored with use-scoped
parse-and-match against `approved-algorithms.md`. Patterns are not a banlist
and a hit is not a verdict.

## Scope controls

Apply before searching, and state them in the report header.

| Default | Rationale |
|---------|-----------|
| **Exclude** `vendor/`, `node_modules/`, `third_party/`, `.git/`, `dist/`, `build/`, `target/`, `*.min.js`, lockfiles | Scored separately as dependencies (leads only, GL-LIB-01) |
| **Exclude** `test/`, `tests/`, `testdata/`, `fixtures/`, `*_test.go`, `test_*.py`, `__tests__/` from **verdict tables**; list notable hits under *Test-only* if the user asks | Test vectors and negative tests legitimately name weak algorithms |
| **Include** docs and READMEs as **claims**, not evidence; evidence is code, config, policy, manifests | README "supports PQC" is a lead for maturity, not proof |
| **Include** container / image build files, CI config, Helm charts, Ansible, systemd units | Where crypto-policies and TLS pins usually hide |
| Large repos: inventory by evidence class first, then follow leads; cap each table at the top findings by priority and give totals | Keep the report readable |

Use `rg --hidden -i` (ripgrep) when available; fall back to `grep -rEin`.
**Always case-insensitive**: OpenSSH (`mlkem768x25519-sha256`), Go lowercase
packages, Python module names, and config files vary case.

## Pattern set A: allowlist anchors (PQC and approved names)

```bash
rg -ni --hidden -g '!vendor' -g '!node_modules' -g '!**/testdata/**' \
  "ML.?KEM|MLKEM|ML.?DSA|MLDSA|SLH.?DSA|SLHDSA|SPHINCS|\bLMS\b|HSS/LMS|XMSS|SecP(256|384)r1MLKEM|AES.?256|A256GCM|aes256(gcm|ccm)|SHA.?(384|512)|SHA3|SHAKE|Argon2|PBKDF2|TLS.?1\.?3|TLSv1_3|VersionTLS13"
```

Draft `Kyber` / `Dilithium` names are deliberately **not** in set A: they are
findings to replace, not allowlist anchors (set B).

## Pattern set B: other crypto identifiers (candidates to parse)

```bash
rg -ni --hidden -g '!vendor' -g '!node_modules' -g '!**/testdata/**' \
  "Kyber|Dilithium|CRYSTALS|\bRSA\b|RSA.?OAEP|RSA.?PSS|ECDSA|ECDHE?|ECDH-ES|\bDSA\b|Ed25519|Ed448|X25519|X448|Curve25519|secp(256|384|521)|prime256v1|nistp(256|384|521)|\bP-?(256|384|521)\b|ffdhe|sntrup|AES.?(128|192)|A128|A192|ChaCha20|XChaCha|Poly1305|\bGCM\b|\bCCM\b|\bCBC\b|\bCTR\b|\bECB\b|\bXTS\b|3DES|DES-EDE|\bRC4\b|Blowfish|\bMD5\b|SHA.?1\b|SHA.?256|HMAC|CMAC|GMAC|KMAC|HKDF|scrypt|bcrypt|crypt\(|\b(RS|PS|ES|HS)(256|384|512)\b|EdDSA"
```

## Pattern set C: config keys and protocol / policy hooks

```bash
rg -ni --hidden -g '!vendor' -g '!node_modules' \
  "MinVersion|MaxVersion|CurvePreferences|CipherSuites|cipher_suites?|ciphersuites?|ssl_version|ssl_protocols|SSLProtocol|ssl_min_protocol_version|ssl_max_protocol_version|tls[-_]min[-_]version|tls[-_]max[-_]version|tls_minimum_protocol_version|tls_maximum_protocol_version|PROTOCOL_TLS|TLSv1_[0-2]|SSLv[23]|NamedGroup|\bgroups\s*[=:]|Groups\b|set1_groups|Ciphersuites|KexAlgorithms|HostKeyAlgorithms|PubkeyAcceptedAlgorithms|CASignatureAlgorithms|\bike\s*=|\besp\s*=|\bah\s*=|update-crypto-policies|crypto-policies|CRYPTO_POLICY|fips\s*[=:]\s*(1|true)|fips[-_]mode|FIPS|\"alg\"\s*:|algorithm\s*=|algorithms\s*=|signatureAlgorithm|SignatureAlgorithm|keyAlgorithm|hashAlgorithm|digest"
```

## Pattern set D: call sites

```bash
rg -ni --hidden -g '!vendor' -g '!node_modules' \
  "\.(Sign|Verify|Encrypt|Decrypt|Seal|Open|Encapsulate|Decapsulate|GenerateKey|NewCipher|NewGCM|NewCBC)\b|sign\(|verify\(|encrypt\(|decrypt\(|seal\(|open\(|encapsulate|decapsulate|generate_private_key|hashlib\.|hmac\.new|Cipher\.getInstance|KeyPairGenerator|Signature\.getInstance|MessageDigest\.getInstance|SSLContext\.getInstance|EVP_|SSL_CTX_set|gnutls_priority|NSS_Set|crypto/tls|crypto/rsa|crypto/ecdsa|crypto/ed25519|crypto/mlkem|liboqs|oqs"
```

## Pattern set E: dependencies and providers (leads only)

```bash
rg -ni -g 'requirements*.txt' -g 'pyproject.toml' -g 'go.mod' -g 'Cargo.toml' -g 'pom.xml' -g 'build.gradle*' -g 'package.json' -g '*.spec' -g 'Containerfile*' -g 'Dockerfile*' \
  "openssl|libressl|boringssl|wolfssl|mbedtls|gnutls|nss|bouncycastle|bcprov|cryptography|pycryptodome|pynacl|libsodium|sodium|ring|rustls|aws-lc|liboqs|oqs|pqcrypto|tink|paramiko|libssh|asyncssh|golang\.org/x/crypto|cloudflare/circl|jose|jsonwebtoken|pyjwt|jwcrypto|nimbus"
```

## Per-ecosystem cheat sheet

Where each ecosystem puts KEX groups, TLS version pins, cipher suites, and
signature algorithms. Use this to map a hit to a **use** and a **surface**.

| Ecosystem | KEX / groups | TLS version pin | Cipher suites | Sign | Notes |
|-----------|--------------|-----------------|---------------|------|-------|
| **Go** `crypto/tls` | `CurvePreferences: []tls.CurveID{tls.X25519MLKEM768, ...}`; default enables X25519MLKEM768 in Go ≥ 1.24 | `MinVersion` is a **floor**; `MaxVersion: tls.VersionTLS12` is the **blocker** | `CipherSuites` (TLS 1.2 only; 1.3 suites not configurable) | `crypto/rsa`, `crypto/ecdsa`, `crypto/ed25519`; `x509.SignatureAlgorithm` | `GODEBUG=tlsmlkem=0` disables PQC |
| **OpenSSL** ≥ 3.5 | `SSL_CTX_set1_groups_list("X25519MLKEM768:X25519")`, `Groups =` in `openssl.cnf`, `-groups` | `SSL_CTX_set_max_proto_version(TLS1_2_VERSION)`, `MaxProtocol = TLSv1.2`, `-no_tls1_3` | `Ciphersuites` (1.3), `CipherString` (1.2) | `EVP_PKEY_*`, `EVP_DigestSign*`; `-sigalgs` | System crypto-policies write `/etc/crypto-policies/back-ends/opensslcnf.config` |
| **Python** `ssl` | `SSLContext.set_groups()` (3.14+) else OpenSSL defaults | `ssl.PROTOCOL_TLSv1_2` (exclusive pin, **blocker**); `maximum_version = TLSVersion.TLSv1_2` (blocker); `minimum_version = TLSv1_2` (floor, OK) | `set_ciphers()` | `cryptography` `hazmat` (`rsa`, `ec`, `ed25519`); no PQC yet | `PROTOCOL_TLS_CLIENT` / `PROTOCOL_TLS` negotiate highest |
| **Java** JSSE | `jdk.tls.namedGroups` system property; `SSLParameters.setNamedGroups` (JDK 20+) | `SSLContext.getInstance("TLSv1.2")` is a **hint not a ceiling**; `setProtocols(new String[]{"TLSv1.2"})` is the blocker; `jdk.tls.client.protocols` | `setCipherSuites`, `jdk.tls.*.cipherSuites` | `Signature.getInstance("SHA256withRSA")` → sign RSA + hash SHA-256; JDK 24+ `ML-DSA`, `ML-KEM` | BouncyCastle `bcpqc` provides PQC |
| **Node.js** | `tls.DEFAULT_ECDH_CURVE`, `ecdhCurve` option; OpenSSL 3.5-based Node offers X25519MLKEM768 | `maxVersion: 'TLSv1.2'` (blocker); `minVersion` floor | `ciphers` | `crypto.sign`, `crypto.createSign` | |
| **Rust** `rustls` | `kx_groups` / `X25519MLKEM768` in `rustls-post-quantum` | `versions` list excluding TLS13 | `cipher_suites` | `ring`, `aws-lc-rs` | |
| **nginx** | `ssl_ecdh_curve X25519MLKEM768:X25519;` | `ssl_protocols TLSv1.2;` (no 1.3 → blocker); `ssl_protocols TLSv1.2 TLSv1.3;` OK | `ssl_ciphers`, `ssl_conf_command Ciphersuites` | | |
| **Apache httpd** | `SSLOpenSSLConfCmd Groups` / `Curves` | `SSLProtocol -all +TLSv1.2` (blocker) | `SSLCipherSuite` | | |
| **HAProxy** | `curves X25519MLKEM768:X25519` | `ssl-max-ver TLSv1.2` (blocker); `ssl-min-ver` floor | `ciphers`, `ciphersuites` | | |
| **Envoy** | `tls_params.ecdh_curves` | `tls_maximum_protocol_version: TLSv1_2` (blocker) | `cipher_suites` | | |
| **Kubernetes / kube-apiserver etc.** | not configurable (Go defaults) | `--tls-min-version` is a floor only | `--tls-cipher-suites` (1.2 only) | | PQC follows Go version |
| **PostgreSQL** | `ssl_groups` (18+), `ssl_ecdh_curve` | `ssl_max_protocol_version = 'TLSv1.2'` (blocker); `ssl_min_protocol_version` floor | `ssl_ciphers`, `ssl_tls13_ciphers` | | |
| **OpenSSH** | `KexAlgorithms mlkem768x25519-sha256,sntrup761x25519-sha512@openssh.com,...` | n/a | `Ciphers` | `HostKeyAlgorithms`, `PubkeyAcceptedAlgorithms`, `CASignatureAlgorithms` | `sntrup761x25519` is PQ hybrid but **not** on the Standard → `Vulnerable_Crypto`; crypto-policies writes `/etc/crypto-policies/back-ends/opensshserver.config` |
| **Libreswan / strongSwan** | `ike=aes256gcm16-prfsha384;x25519` (dh group after `;`), `ikev2=`, `esp=` | n/a | in `ike=` / `esp=` | `authby=`, `rsasigkey`, `ecdsa` | Libreswan ML-KEM via `ml_kem768` in `ike=` where supported |
| **JWT / JOSE** | JWE `alg` (`RSA-OAEP-256`, `ECDH-ES+A256KW`) | n/a | JWE `enc` (`A256GCM`) | JWS `alg` (`RS256`, `ES384`, `EdDSA`); `HS*` is `mac` | PyJWT `algorithm=`, jose `algorithms:` |
| **Sigstore / cosign / RPM / container signing** | n/a | n/a | n/a | `cosign sign --key` (ECDSA P-256 default); `rpm --addsign` GPG RSA/EdDSA; `skopeo`/`podman` policy.json | Check dual-sign: multiple signatures on one artifact |
| **RHEL crypto-policies** | `DEFAULT` on RHEL 10.1+ enables ML-KEM hybrids | `FIPS`, `LEGACY`, `FUTURE`, custom `*.pmod` subpolicies | | | `update-crypto-policies --show`; image bake vs runtime |

## TLS version pin: floor vs ceiling

| Pattern | Meaning | Treatment |
|---------|---------|-----------|
| `MinVersion: tls.VersionTLS12`, `minimum_version = TLSv1_2`, `ssl_protocols TLSv1.2 TLSv1.3`, `--tls-min-version=VersionTLS12`, `ssl-min-ver TLSv1.2` | **Floor** — TLS 1.3 still negotiates | Not a blocker. Score `TLS-1.3` as `Quantum_Safe` if 1.3 is effectively offered; note the floor |
| `MaxVersion: tls.VersionTLS12`, `maximum_version = TLSv1_2`, `ssl.PROTOCOL_TLSv1_2`, `ssl_protocols TLSv1.2;`, `SSLProtocol -all +TLSv1.2`, `ssl-max-ver TLSv1.2`, `tls_maximum_protocol_version: TLSv1_2`, `setProtocols({"TLSv1.2"})`, `-no_tls1_3`, `MaxProtocol = TLSv1.2` | **Ceiling or exclusive pin** — TLS 1.3 cannot negotiate | **PQC protocol blocker** (`PSS.PQC.06.02`) + `Vulnerable_Crypto` protocol row |
| `MinVersion: tls.VersionTLS10/11`, `ssl_protocols TLSv1 TLSv1.1 TLSv1.2 TLSv1.3` | Weak floor, 1.3 still offered | Not a PQC blocker; note legacy floor under guidelines (GL-POLICY-01 if it bypasses crypto-policies) |

## Dependency hits are leads

A library name in a manifest never gets a verdict. Follow into call sites and
config. Note bundled vs system crypto under **GL-LIB-01**. Note PQC-capable
libraries with no product wiring as **Not evident** maturity, not PQ-Capable.

## Maintenance

Add patterns when a scan misses a real identifier. Bump MINOR for new tokens
or ecosystems, MAJOR if scope defaults change. Keep this file in sync with
Aliases in `approved-algorithms.md`.
