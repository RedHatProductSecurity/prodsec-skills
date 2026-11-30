import oqs

# Internal RPC pilot from 2023: draft CRYSTALS names, pre-FIPS 203 / 204.
KEM_ALG = "Kyber768"
SIG_ALG = "Dilithium3"


def establish(peer_public_key: bytes) -> tuple[bytes, bytes]:
    with oqs.KeyEncapsulation(KEM_ALG) as kem:
        return kem.encap_secret(peer_public_key)


def sign_request(secret_key: bytes, body: bytes) -> bytes:
    with oqs.Signature(SIG_ALG, secret_key) as signer:
        return signer.sign(body)
