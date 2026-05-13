"""Atomic file-writing helpers for run storage."""

from __future__ import annotations

import json
import os
import tempfile
from collections.abc import Iterable
from pathlib import Path
from typing import Any

from molsemble.core.fingerprints import to_json_data


def atomic_write_text(
    path: str | Path,
    text: str,
    *,
    encoding: str = 'utf-8',
) -> None:
    """Write text through a same-directory temporary file replacement.

    Args:
        path: Target file path.
        text: Text to write.
        encoding: Text encoding.

    Raises:
        OSError: If writing, flushing, syncing, or replacing the file fails.
    """
    target = Path(path)
    target.parent.mkdir(parents=True, exist_ok=True)
    temporary_path: Path | None = None
    try:
        with tempfile.NamedTemporaryFile(
            'w',
            encoding=encoding,
            dir=target.parent,
            prefix=f'.{target.name}.',
            suffix='.tmp',
            delete=False,
        ) as temporary_file:
            temporary_path = Path(temporary_file.name)
            temporary_file.write(text)
            temporary_file.flush()
            os.fsync(temporary_file.fileno())
        os.replace(temporary_path, target)
    except Exception:
        if temporary_path is not None:
            try:
                temporary_path.unlink(missing_ok=True)
            except OSError:
                pass
        raise


def atomic_write_json(
    path: str | Path,
    value: Any,
    *,
    indent: int = 2,
) -> None:
    """Atomically write a JSON file.

    Args:
        path: Target JSON path.
        value: JSON-compatible value or supported Pydantic model.
        indent: JSON indentation level.

    Raises:
        TypeError: If the value cannot be serialized as JSON.
        OSError: If the target cannot be written.
    """
    text = json.dumps(
        to_json_data(value),
        sort_keys=True,
        indent=indent,
        ensure_ascii=False,
        allow_nan=False,
    )
    atomic_write_text(path, f'{text}\n')


def atomic_write_jsonl(path: str | Path, values: Iterable[Any]) -> None:
    """Atomically write newline-delimited JSON records.

    Args:
        path: Target JSONL path.
        values: JSON-compatible values or supported Pydantic models.

    Raises:
        TypeError: If any value cannot be serialized as JSON.
        OSError: If the target cannot be written.
    """
    lines = [
        json.dumps(
            to_json_data(value),
            sort_keys=True,
            separators=(',', ':'),
            ensure_ascii=False,
            allow_nan=False,
        )
        for value in values
    ]
    text = ''.join(f'{line}\n' for line in lines)
    atomic_write_text(path, text)
