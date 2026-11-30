import os

from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.ciphers.aead import AESGCM, ChaCha20Poly1305
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC

# Backups are retained for 15 years.
BACKUP_KEY = AESGCM.generate_key(bit_length=256)


def seal_backup(data: bytes) -> bytes:
    nonce = os.urandom(12)
    return nonce + AESGCM(BACKUP_KEY).encrypt(nonce, data, None)


def seal_archive(key: bytes, data: bytes) -> bytes:
    nonce = os.urandom(12)
    return nonce + ChaCha20Poly1305(key).encrypt(nonce, data, None)


def hash_password(password: bytes, salt: bytes) -> bytes:
    kdf = PBKDF2HMAC(algorithm=hashes.SHA256(), length=32, salt=salt, iterations=600_000)
    return kdf.derive(password)
