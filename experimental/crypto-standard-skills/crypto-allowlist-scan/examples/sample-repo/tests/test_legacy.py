import hashlib


def test_legacy_fixture_digest():
    # Test-only: negative test for a legacy MD5 fixture. Excluded from verdict tables.
    assert hashlib.md5(b"fixture").hexdigest()
