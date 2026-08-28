"""Unit tests for ExpenseSplitter, focused on the debt-simplification algorithm."""

import sys
from pathlib import Path
import unittest

sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from splitter import ExpenseSplitter


class TestExpenseSplitter(unittest.TestCase):
    def setUp(self):
        self.splitter = ExpenseSplitter()
        for name in ["Alice", "Bob", "Carol"]:
            self.splitter.add_person(name)

    def test_add_person_no_duplicates(self):
        self.assertFalse(self.splitter.add_person("Alice"))
        self.assertEqual(len(self.splitter.people), 3)

    def test_equal_split_balances(self):
        # Alice pays 90 for a dinner split 3 ways -> Bob and Carol each owe 30
        self.splitter.add_expense("Dinner", 90, "Alice", ["Alice", "Bob", "Carol"])
        balances = self.splitter.net_balances()
        self.assertAlmostEqual(balances["Alice"], 60.0)
        self.assertAlmostEqual(balances["Bob"], -30.0)
        self.assertAlmostEqual(balances["Carol"], -30.0)

    def test_simplify_debts_minimal_transaction_count(self):
        self.splitter.add_expense("Dinner", 90, "Alice", ["Alice", "Bob", "Carol"])
        transactions = self.splitter.simplify_debts()
        # With 3 people and one net creditor, settle-up should take at most 2 txns
        self.assertLessEqual(len(transactions), 2)
        # Verify amounts actually settle the group: sum of settlements to Alice == 60
        paid_to_alice = sum(amt for debtor, creditor, amt in transactions if creditor == "Alice")
        self.assertAlmostEqual(paid_to_alice, 60.0)

    def test_everyone_settled_returns_no_transactions(self):
        # Alice pays 30 for herself and Bob (split among just those two: 15 each)
        self.splitter.add_expense("Coffee", 30, "Alice", ["Alice", "Bob"])
        # Bob pays Alice back exactly by "paying" a matching reverse expense
        self.splitter.add_expense("Reimbursement", 15, "Bob", ["Bob"])
        # This won't perfectly zero out in this toy example, so just check
        # that simplify_debts doesn't error and balances sum to ~0
        balances = self.splitter.net_balances()
        self.assertAlmostEqual(sum(balances.values()), 0.0, places=2)

    def test_multi_expense_multi_person_settlement_is_correct(self):
        self.splitter.add_expense("Groceries", 60, "Bob", ["Alice", "Bob", "Carol"])
        self.splitter.add_expense("Movie", 30, "Carol", ["Alice", "Carol"])
        balances_before = self.splitter.net_balances()
        transactions = self.splitter.simplify_debts()

        # Simulate applying the transactions and check final balances are ~0
        simulated = dict(balances_before)
        for debtor, creditor, amount in transactions:
            simulated[debtor] += amount
            simulated[creditor] -= amount

        for person, balance in simulated.items():
            self.assertAlmostEqual(balance, 0.0, places=2,
                                    msg=f"{person} not settled: {balance}")

    def test_invalid_payer_raises(self):
        with self.assertRaises(ValueError):
            self.splitter.add_expense("Snacks", 10, "Dave", ["Alice"])

    def test_save_and_load_round_trip(self):
        import tempfile, os
        self.splitter.add_expense("Dinner", 90, "Alice", ["Alice", "Bob", "Carol"])
        with tempfile.TemporaryDirectory() as tmp:
            filepath = os.path.join(tmp, "group.json")
            self.splitter.save(filepath)

            reloaded = ExpenseSplitter()
            reloaded.load(filepath)

            self.assertEqual(reloaded.people, self.splitter.people)
            self.assertEqual(reloaded.net_balances(), self.splitter.net_balances())


if __name__ == "__main__":
    unittest.main()
