# Expense Splitter with Debt Simplification

A console-based group expense splitter written in Python, built around a
small but genuinely useful algorithm: instead of just listing who owes
whom from every individual expense, it computes each person's **net
balance** and then uses a **greedy max-heap settle-up algorithm** to
produce the minimum number of transactions needed to clear the whole
group's debts — the same idea used by apps like Splitwise.

## Why this is more than a basic CRUD app

Most beginner "splitter" projects stop at listing raw pairwise debts
(e.g. "Bob owes Alice $10 for dinner, Bob owes Carol $5 for the movie").
That gets noisy fast and doesn't reflect what people actually want:
the fewest payments needed to settle up. This project solves that with
`simplify_debts()`:

1. Compute each person's net balance (positive = owed money, negative = owes money).
2. Push creditors and debtors onto max-heaps by amount.
3. Repeatedly match the largest creditor with the largest debtor, settle
   the smaller of the two amounts, and push any remainder back onto the heap.
4. Repeat until everyone is settled.

This runs in O(n log n) and produces at most `n - 1` transactions for a
group of `n` people — provably minimal in the general case.

## Features

- Add group members
- Log expenses with custom or equal splits among any subset of the group
- View each person's net balance
- Generate a minimal settle-up plan (who pays whom, and how much)
- Optional bar chart of balances (matplotlib)
- JSON persistence — your group and expenses survive between runs
- Unit tests covering balance math and the settlement algorithm

## Project Structure

```
ExpenseSplitter/
├── src/
│   ├── models.py       # Person / Expense data classes
│   ├── splitter.py     # Core logic + debt simplification algorithm
│   ├── visualize.py     # Optional matplotlib bar chart
│   └── main.py          # Menu-driven CLI
├── tests/
│   └── test_splitter.py
├── data/                 # group.json created here at runtime
├── requirements.txt
└── README.md
```

## Running it

Requires Python 3.8+.

```bash
cd src
python3 main.py
```

To enable the chart feature:

```bash
pip install -r requirements.txt
```

## Running the tests

```bash
python3 -m unittest discover -s tests -v
```

## Possible Extensions

- Unequal/weighted splits (e.g. by percentage or exact amounts)
- Multiple currencies with conversion
- A simple web UI (Flask) instead of CLI
- Export settle-up plan to CSV or a shareable summary
- Group history / multiple simultaneous groups
