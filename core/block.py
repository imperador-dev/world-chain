
"""WORLD CHAIN — Educational block model."""

from __future__ import annotations

import hashlib
import json
from dataclasses import dataclass
from typing import Any


@dataclass(frozen=True)
class Block:
    index: int
    timestamp: int
    transactions: tuple[dict[str, Any], ...]
    previous_hash: str
    nonce: int = 0

    def calculate_hash(self) -> str:
        """Calculate the block's SHA-256 hash."""
        payload = {
            "index": self.index,
            "timestamp": self.timestamp,
            "transactions": list(self.transactions),
            "previous_hash": self.previous_hash,
            "nonce": self.nonce,
        }

        encoded = json.dumps(
            payload,
            sort_keys=True,
            separators=(",", ":"),
            ensure_ascii=False,
        ).encode("utf-8")

        return hashlib.sha256(encoded).hexdigest()
