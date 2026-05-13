"""Tests for storage checksum helpers."""

from __future__ import annotations

import hashlib

from molsemble.storage.checksums import sha256_file


def test_sha256_file_returns_expected_digest(tmp_path):
    """File checksum helper should match hashlib.sha256."""
    target = tmp_path / 'artifact.txt'
    payload = b'molsemble artifact\n'
    target.write_bytes(payload)

    assert sha256_file(target) == hashlib.sha256(payload).hexdigest()
