
"""WORLD CHAIN — Educational Proof of Work."""

from dataclasses import dataclass

from core.block import Block


@dataclass(frozen=True)
class ProofOfWork:
    difficulty: int = 2

    def __post_init__(self):
        if not 1 <= self.difficulty <= 5:
            raise ValueError("Difficulty must be between 1 and 5")

    def verify(self, block: Block) -> bool:
        """Verify the educational proof attached to a block."""
        prefix = "0" * self.difficulty
        return block.calculate_hash().startswith(prefix)
