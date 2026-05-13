"""Tests for atomic storage writers."""

from __future__ import annotations

import json

from molsemble.storage.atomic import (
    atomic_write_json,
    atomic_write_jsonl,
    atomic_write_text,
)


def test_atomic_write_text_creates_parent_directories(tmp_path):
    """Text writes should create parent directories and write the full value."""
    target = tmp_path / 'nested' / 'value.txt'

    atomic_write_text(target, 'hello')

    assert target.read_text(encoding='utf-8') == 'hello'


def test_atomic_write_json_writes_valid_json(tmp_path):
    """JSON writes should produce parseable JSON files."""
    target = tmp_path / 'manifest.json'

    atomic_write_json(target, {'b': 2, 'a': 1})

    assert json.loads(target.read_text(encoding='utf-8')) == {'a': 1, 'b': 2}


def test_atomic_write_jsonl_writes_one_json_object_per_line(tmp_path):
    """JSONL writes should produce one compact JSON record per line."""
    target = tmp_path / 'registry.jsonl'

    atomic_write_jsonl(target, [{'a': 1}, {'b': 2}])

    lines = target.read_text(encoding='utf-8').splitlines()
    assert [json.loads(line) for line in lines] == [{'a': 1}, {'b': 2}]
