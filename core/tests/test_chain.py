
import unittest

from core.chain import WorldChain


class TestWorldChain(unittest.TestCase):

    def setUp(self):
        self.chain = WorldChain({
            "alice-demo": 1000,
            "bob-demo": 0,
        })

    def test_genesis_block_exists(self):
        self.assertEqual(len(self.chain.blocks), 1)
        self.assertEqual(self.chain.latest_block.index, 0)
        self.assertTrue(self.chain.verify_integrity())

    def test_submit_transfer(self):
        tx = self.chain.submit_transfer(
            "alice-demo", "bob-demo", 100
        )

        self.assertEqual(tx["amount"], 100)
        self.assertEqual(len(self.chain.pending_transactions), 1)

    def test_produce_block_updates_balances(self):
        self.chain.submit_transfer(
            "alice-demo", "bob-demo", 100
        )
        block = self.chain.produce_block()

        self.assertEqual(block.index, 1)
        self.assertEqual(self.chain.get_balance("alice-demo"), 900)
        self.assertEqual(self.chain.get_balance("bob-demo"), 100)
        self.assertEqual(len(self.chain.pending_transactions), 0)

    def test_insufficient_balance_is_rejected(self):
        with self.assertRaises(ValueError):
            self.chain.submit_transfer(
                "alice-demo", "bob-demo", 2000
            )

    def test_invalid_amount_is_rejected(self):
        with self.assertRaises(ValueError):
            self.chain.submit_transfer(
                "alice-demo", "bob-demo", 0
            )

    def test_pending_transfers_cannot_overspend(self):
        self.chain.submit_transfer(
            "alice-demo", "bob-demo", 700
        )

        with self.assertRaises(ValueError):
            self.chain.submit_transfer(
                "alice-demo", "bob-demo", 400
            )

    def test_block_integrity(self):
        self.chain.submit_transfer(
            "alice-demo", "bob-demo", 50
        )
        self.chain.produce_block()

        self.assertTrue(self.chain.verify_integrity())

    def test_tampered_block_is_detected(self):
        self.chain.submit_transfer(
            "alice-demo", "bob-demo", 50
        )
        self.chain.produce_block()

        self.chain.blocks[1].transactions[0]["amount"] = 999

        self.assertFalse(self.chain.verify_integrity())


if __name__ == "__main__":
    unittest.main()
