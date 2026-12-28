
"""WORLD CHAIN — Local development node.

Educational prototype only.
Uses fictional demo units and an in-memory ledger.
It is not a production blockchain or a financial service.
"""

from __future__ import annotations

from typing import Any

from core.chain import WorldChain


class WorldNode:
    """Local node interface for the WORLD CHAIN development network."""

    NETWORK_NAME = "world-chain-devnet"
    ASSET_NAME = "WRC-DEMO"

    def __init__(
        self,
        initial_balances: dict[str, int] | None = None,
    ) -> None:
        self.chain = WorldChain(initial_balances or {})

    def get_status(self) -> dict[str, Any]:
        """Return a summary of the local node."""
        latest = self.chain.latest_block

        return {
            "network": self.NETWORK_NAME,
            "asset": self.ASSET_NAME,
            "monetary_value": None,
            "status": "running",
            "block_height": latest.index,
            "latest_block_hash": latest.block_hash,
            "pending_transactions": len(
                self.chain.pending_transactions
            ),
            "integrity": self.chain.verify_integrity(),
        }

    def get_block(self, block_index: int) -> dict[str, Any] | None:
        """Return a block by its index."""
        if (
            not isinstance(block_index, int)
            or isinstance(block_index, bool)
            or block_index < 0
            or block_index >= len(self.chain.blocks)
        ):
            return None

        block = self.chain.blocks[block_index]

        return {
            "index": block.index,
            "timestamp": block.timestamp,
            "transactions": [
                transaction.copy()
                for transaction in block.transactions
            ],
            "previous_hash": block.previous_hash,
            "block_hash": block.block_hash,
        }

    def get_balance(self, address: str) -> int:
        """Return a fictional demo balance."""
        if not isinstance(address, str) or not address.strip():
            raise ValueError("A valid demo address is required")

        return self.chain.get_balance(address)

    def submit_demo_transfer(
        self,
        sender: str,
        recipient: str,
        amount: int,
    ) -> dict[str, Any]:
        """Submit a fictional transfer to the local pending queue."""
        return self.chain.submit_transfer(
            sender,
            recipient,
            amount,
        )

    def produce_block(self) -> dict[str, Any]:
        """Produce a local block containing pending demo transfers."""
        block = self.chain.produce_block()

        return {
            "index": block.index,
            "timestamp": block.timestamp,
            "transaction_count": len(block.transactions),
            "previous_hash": block.previous_hash,
            "block_hash": block.block_hash,
        }

    def verify(self) -> bool:
        """Check the basic hash-chain integrity."""
        return self.chain.verify_integrity()

    def export_state(self) -> dict[str, Any]:
        """Export the current local development state."""
        return self.chain.export()


if __name__ == "__main__":
    node = WorldNode(
        initial_balances={
            "alice-demo": 1000,
            "bob-demo": 0,
        }
    )

    print("WORLD CHAIN — LOCAL DEVELOPMENT NODE")
    print("-------------------------------------")
    print("Status:", node.get_status())
    print("Alice demo balance:", node.get_balance("alice-demo"))
    print("Bob demo balance:", node.get_balance("bob-demo"))
    print("Integrity:", node.verify())
    print("Notice: WRC-DEMO has no monetary value.")
