"""Canonical JSON and content-addressed receipt helpers."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path
from typing import Any, Mapping


def canonical_json(value: Any) -> bytes:
    return json.dumps(
        value,
        sort_keys=True,
        separators=(",", ":"),
        ensure_ascii=False,
    ).encode("utf-8")


def sha256_value(value: Any) -> str:
    return hashlib.sha256(canonical_json(value)).hexdigest()


def sha256_file(path: str | Path) -> str:
    digest = hashlib.sha256()
    with Path(path).open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def seal(body: Mapping[str, Any]) -> dict[str, Any]:
    payload = dict(body)
    payload.pop("receipt_sha256", None)
    payload["receipt_sha256"] = sha256_value(payload)
    return payload


def verify_seal(receipt: Mapping[str, Any]) -> dict[str, Any]:
    claimed = receipt.get("receipt_sha256")
    body = dict(receipt)
    body.pop("receipt_sha256", None)
    computed = sha256_value(body)
    valid = (
        isinstance(claimed, str)
        and len(claimed) == 64
        and all(character in "0123456789abcdef" for character in claimed)
        and claimed == computed
    )
    return {
        "valid": valid,
        "claimed_sha256": claimed,
        "computed_sha256": computed,
    }
