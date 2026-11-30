import hashlib
import ssl

import jwt

# Exclusive TLS 1.2 pin: TLS 1.3 cannot negotiate.
ctx = ssl.SSLContext(ssl.PROTOCOL_TLSv1_2)


def issue_token(payload, private_key):
    return jwt.encode(payload, private_key, algorithm="ES384")


def verify_legacy_token(token, shared_secret):
    return jwt.decode(token, shared_secret, algorithms=["HS256"])


def cache_key(url: str) -> str:
    # Non-security use: content-addressed cache key.
    return hashlib.sha256(url.encode()).hexdigest()
