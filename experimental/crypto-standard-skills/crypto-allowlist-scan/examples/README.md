# Examples

`sample-repo/` is a synthetic fixture that exercises the rules most likely to
regress: cipher-suite decomposition, TLS floor vs ceiling, OpenSSH hybrid
names, JOSE `alg` values, the symmetric AEAD rule, the silence rule for `mac`,
non-security hashing, draft `Kyber` / `Dilithium` names, and test-code
exclusion.

`expected-report.md` is the golden output. After changing any rule or
reference file, run the skill against `sample-repo/` and diff the result:
verdicts, priorities, `pq_capable_ok`, maturity labels and counts should
match. Wording in Notes may differ.

Add a new file to the fixture whenever a real scan exposes a miss, and update
the golden report in the same change.
