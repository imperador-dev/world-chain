
"""WORLD CHAIN — Educational local testnet core.

This is a prototype, NOT a production blockchain.
It has no networking, cryptographic signatures, consensus,
real wallets, or monetary value.
"""

from __future__ import annotations

import hashlib
import json
import time
from dataclasses import dataclass
from typing import Any


def canonical_json(data: Any) -> str:
    """Return deterministic JSON for hashing."""
    return json.dumps(
        data,
        sort_keys=True,
        separators=(",", ":"),
        ensure_ascii=False,
    )


@dataclass
class Block:
    index: int
    timestamp: float
    transactions: list[dict[str, Any]]
    previous_hash: str
    block_hash: str = ""

    def hash_payload(self) -> dict[str, Any]:
        return {
            "index": self.index,
            "timestamp": self.timestamp,
            "transactions": self.transactions,
            "previous_hash": self.previous_hash,
        }

    def calculate_hash(self) -> str:
        payload = canonical_json(self.hash_payload()).encode("utf-8")
        return hashlib.sha256(payload).hexdigest()


class WorldChain:
    """A small in-memory ledger for local testing only."""

    def __init__(self, initial_balances: dict[str, int] | None = None):
        self.pending_transactions: list[dict[str, Any]] = []
        self.blocks: list[Block] = []
        self.balances: dict[str, int] = {}

        genesis = Block(
            index=0,
            timestamp=0,
            transactions=[],
            previous_hash="0" * 64,
        )
        genesis.block_hash = genesis.calculate_hash()
        self.blocks.append(genesis)

        # Test-only allocations. Amounts are integer demo units.
        for address, amount in (initial_balances or {}).items():
            if not address or not isinstance(amount, int) or amount < 0:
                raise ValueError("Invalid initial test balance")
            self.balances[address] = amount

    @property
    def latest_block(self) -> Block:
        return self.blocks[-1]

    def submit_transfer(
        self, sender: str, recipient: str, amount: int
    ) -> dict[str, Any]:
        """Queue a fictional transfer for the next block."""
        if not sender or not recipient:
            raise ValueError("Sender and recipient are required")
        if sender == recipient:
            raise ValueError("Sender and recipient must differ")
        if not isinstance(amount, int) or isinstance(amount, bool) or amount <= 0:
            raise ValueError("Amount must be a positive integer")

        available = self.balances.get(sender, 0)
        for tx in self.pending_transactions:
            if tx["sender"] == sender:
                available -= tx["amount"]

        if available < amount:
            raise ValueError("Insufficient demo balance")

        transaction = {
            "sender": sender,
            "recipient": recipient,
            "amount": amount,
        }
        transaction["id"] = hashlib.sha256(
            canonical_json(transaction).encode("utf-8")
        ).hexdigest()

        self.pending_transactions.append(transaction)
        return transaction.copy()

    def produce_block(self) -> Block:
        """Commit pending demo transactions into a new local block."""
        transactions = [tx.copy() for tx in self.pending_transactions]

        block = Block(
            index=len(self.blocks),
            timestamp=time.time(),
            transactions=transactions,
            previous_hash=self.latest_block.block_hash,
        )
        block.block_hash = block.calculate_hash()

        # Apply transactions after constructing the block.
        for tx in transactions:
            sender = tx["sender"]
            recipient = tx["recipient"]
            amount = tx["amount"]

            self.balances[sender] = self.balances.get(sender, 0) - amount
            self.balances[recipient] = self.balances.get(recipient, 0) + amount

        self.blocks.append(block)
        self.pending_transactions.clear()
        return block

    def verify_integrity(self) -> bool:
        """Check hashes and links. This is not a security audit."""
        for index, block in enumerate(self.blocks):
            if block.index != index:
                return False
            if block.block_hash != block.calculate_hash():
                return False

            if index == 0:
                if block.previous_hash != "0" * 64:
                    return False
            elif block.previous_hash != self.blocks[index - 1].block_hash:
                return False

        return True

    def get_balance(self, address: str) -> int:
        return self.balances.get(address, 0)

    def export(self) -> dict[str, Any]:
        return {
            "network": "world-chain-devnet",
            "asset": "WRC-DEMO",
            "monetary_value": None,
            "blocks": [
                {
                    **block.hash_payload(),
                    "block_hash": block.block_hash,
                }
                for block in self.blocks
            ],
            "pending_transactions": self.pending_transactions,
            "balances": self.balances,
        }


if __name__ == "__main__":
    chain = WorldChain({"alice-demo": 1000, "bob-demo": 0})

    chain.submit_transfer("alice-demo", "bob-demo", 25)
    block = chain.produce_block()

    print("WORLD CHAIN LOCAL TESTNET")
    print("Block:", block.index)
    print("Hash:", block.block_hash)
    print("Alice:", chain.get_balance("alice-demo"))
    print("Bob:", chain.get_balance("bob-demo"))
    print("Integrity:", chain.verify_integrity())
    print("Notice: demo units only; no monetary value.")
