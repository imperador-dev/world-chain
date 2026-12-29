
"""WORLD CHAIN — Genesis block."""

from core.block import Block

GENESIS_PREVIOUS_HASH = "0" * 64

GENESIS_BLOCK = Block(
    index=0,
    timestamp=1798560000,
    transactions=(
        {
            "type": "network_genesis",
            "network": "WORLD CHAIN",
            "asset": "WRC-DEMO",
            "value": "0",
            "note": "Educational demonstration only",
        },
    ),
    previous_hash=GENESIS_PREVIOUS_HASH,
    nonce=0,
)
