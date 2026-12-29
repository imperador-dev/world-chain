
"""WORLD CHAIN — Educational blockchain."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Iterable

from core.block import Block


@dataclass
class Blockchain:
    blocks: list[Block] = field(default_factory=list)

    def add_block(self, block: Block) -> None:
        """Add a block if it correctly follows the current chain."""
        if not self.blocks:
            if block.index != 0 or block.previous_hash != "0" * 64:
                raise ValueError("Invalid genesis block")
        else:
            previous = self.blocks[-1]

            if block.index != previous.index + 1:
                raise ValueError("Invalid block index")

            if block.previous_hash != previous.calculate_hash():
                raise ValueError("Previous hash does not match")

        self.blocks.append(block)

    def is_valid(self) -> bool:
        """Check the links and hashes of every block."""
        for index, block in enumerate(self.blocks):
            if index == 0:
                if block.index != 0 or block.previous_hash != "0" * 64:
                    return False
            else:
                previous = self.blocks[index - 1]

                if block.index != previous.index + 1:
                    return False

                if block.previous_hash != previous.calculate_hash():
                    return False

        return True

    def latest_block(self) -> Block | None:
        return self.blocks[-1] if self.blocks else None

    def __len__(self) -> int:
        return len(self.blocks)
