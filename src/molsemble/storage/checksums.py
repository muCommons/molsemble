"""Checksum helpers for stored artifacts and manifests."""

from __future__ import annotations

import hashlib
from pathlib import Path


def sha256_file(path: str | Path, *, chunk_size: int = 1024 * 1024) -> str:
    """Compute the SHA-256 checksum of a file.

    Args:
        path: File path.
        chunk_size: Number of bytes to read per chunk.

    Returns:
        Hexadecimal SHA-256 digest.

    Raises:
        OSError: If the file cannot be read.
    """
    hasher = hashlib.sha256()
    with Path(path).open('rb') as file_obj:
        for chunk in iter(lambda: file_obj.read(chunk_size), b''):
            hasher.update(chunk)
    return hasher.hexdigest()
