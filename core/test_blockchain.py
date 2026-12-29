
"""WORLD CHAIN — Automated core tests."""

import unittest

from core.block import Block
from core.chain import Blockchain
from core.genesis import GENESIS_BLOCK
from core.consensus import ProofOfWork


class TestWorldChain(unittest.TestCase):

    def test_genesis_block_exists(self):
        self.assertEqual(GENESIS_BLOCK.index, 0)
        self.assertEqual(len(GENESIS_BLOCK.calculate_hash()), 64)

    def test_genesis_block_can_be_added(self):
        chain = Blockchain()
        chain.add_block(GENESIS_BLOCK)

        self.assertEqual(len(chain), 1)
        self.assertTrue(chain.is_valid())

    def test_second_block_links_correctly(self):
        chain = Blockchain()
        chain.add_block(GENESIS_BLOCK)

        previous = chain.latest_block()

        block = Block(
            index=1,
            timestamp=1798560060,
            transactions=(),
            previous_hash=previous.calculate_hash(),
        )

        chain.add_block(block)

        self.assertEqual(len(chain), 2)
        self.assertTrue(chain.is_valid())

    def test_invalid_previous_hash_is_rejected(self):
        chain = Blockchain()
        chain.add_block(GENESIS_BLOCK)

        invalid_block = Block(
            index=1,
            timestamp=1798560060,
            transactions=(),
            previous_hash="invalid",
        )

        with self.assertRaises(ValueError):
            chain.add_block(invalid_block)

    def test_proof_of_work_verification(self):
        chain = Blockchain()
        chain.add_block(GENESIS_BLOCK)

        block = Block(
            index=1,
            timestamp=1798560060,
            transactions=(),
            previous_hash=GENESIS_BLOCK.calculate_hash(),
        )

        proof = ProofOfWork(difficulty=2)

        self.assertEqual(
            proof.verify(block),
            block.calculate_hash().startswith("00"),
        )


if __name__ == "__main__":
    unittest.main()
