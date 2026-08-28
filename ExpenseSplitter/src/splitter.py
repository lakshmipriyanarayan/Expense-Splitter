"""
Core logic for the Expense Splitter.

The interesting part of this project is `simplify_debts`: rather than
reporting every pairwise debt from every expense, it computes each
person's net balance and then greedily matches the largest creditor
with the largest debtor, repeating until everyone is settled. This
minimizes the number of transactions needed to settle the whole group
(a common real-world optimization used by apps like Splitwise).
"""

import json
import heapq
from typing import Dict, List, Tuple
from pathlib import Path

from models import Expense


class ExpenseSplitter:
    def __init__(self):
        self.people: List[str] = []
        self.expenses: List[Expense] = []

    # ---------- Group management ----------

    def add_person(self, name: str) -> bool:
        if name in self.people:
            return False
        self.people.append(name)
        return True

    def add_expense(self, description: str, amount: float, paid_by: str,
                     split_among: List[str]) -> Expense:
        if paid_by not in self.people:
            raise ValueError(f"'{paid_by}' is not a registered member.")
        for person in split_among:
            if person not in self.people:
                raise ValueError(f"'{person}' is not a registered member.")
        if amount <= 0:
            raise ValueError("Amount must be positive.")
        if not split_among:
            raise ValueError("Must split among at least one person.")

        expense = Expense(description, amount, paid_by, split_among)
        self.expenses.append(expense)
        return expense

    # ---------- Balance calculation ----------

    def net_balances(self) -> Dict[str, float]:
        """
        Positive balance = this person is owed money overall.
        Negative balance = this person owes money overall.
        """
        balances = {person: 0.0 for person in self.people}

        for expense in self.expenses:
            share = expense.share_per_person()
            balances[expense.paid_by] += expense.amount
            for person in expense.split_among:
                balances[person] -= share

        return {p: round(b, 2) for p, b in balances.items()}

    # ---------- Debt simplification (the core algorithm) ----------

    def simplify_debts(self) -> List[Tuple[str, str, float]]:
        """
        Returns a minimal list of (debtor, creditor, amount) transactions
        that settle the whole group, using a greedy max-heap approach:

        1. Split people into creditors (owed money) and debtors (owe money).
        2. Repeatedly match the biggest creditor with the biggest debtor.
        3. Settle the smaller of the two amounts, push any remainder back.
        4. Repeat until all balances are (near) zero.

        This is O(n log n) and produces at most (n - 1) transactions for
        n people, which is provably minimal in the general case.
        """
        balances = self.net_balances()

        creditors = []  # max-heap of (-amount, name) for people owed money
        debtors = []    # max-heap of (-amount, name) for people who owe money

        for person, balance in balances.items():
            if balance > 0.01:
                heapq.heappush(creditors, (-balance, person))
            elif balance < -0.01:
                heapq.heappush(debtors, (balance, person))  # already negative

        transactions = []

        while creditors and debtors:
            neg_credit, creditor = heapq.heappop(creditors)
            neg_debt, debtor = heapq.heappop(debtors)

            credit_amount = -neg_credit
            debt_amount = -neg_debt  # positive value of what debtor owes

            settle_amount = round(min(credit_amount, debt_amount), 2)
            if settle_amount <= 0.01:
                continue

            transactions.append((debtor, creditor, settle_amount))

            remaining_credit = round(credit_amount - settle_amount, 2)
            remaining_debt = round(debt_amount - settle_amount, 2)

            if remaining_credit > 0.01:
                heapq.heappush(creditors, (-remaining_credit, creditor))
            if remaining_debt > 0.01:
                heapq.heappush(debtors, (-remaining_debt, debtor))

        return transactions

    # ---------- Persistence ----------

    def save(self, filepath: str) -> None:
        data = {
            "people": self.people,
            "expenses": [e.to_dict() for e in self.expenses],
        }
        Path(filepath).write_text(json.dumps(data, indent=2))

    def load(self, filepath: str) -> None:
        path = Path(filepath)
        if not path.exists():
            return
        data = json.loads(path.read_text())
        self.people = data.get("people", [])
        self.expenses = [Expense.from_dict(e) for e in data.get("expenses", [])]
