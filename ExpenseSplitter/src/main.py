"""Menu-driven CLI for the Expense Splitter."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from splitter import ExpenseSplitter

DATA_FILE = str(Path(__file__).parent.parent / "data" / "group.json")


def print_menu():
    print("\n===== Expense Splitter =====")
    print("1. Add Person")
    print("2. Add Expense")
    print("3. View People")
    print("4. View Net Balances")
    print("5. Simplify Debts (minimal settle-up plan)")
    print("6. Visualize Balances (saves a chart image)")
    print("0. Exit")


def read_float(prompt: str) -> float:
    while True:
        try:
            return float(input(prompt))
        except ValueError:
            print("Please enter a valid number.")


def main():
    splitter = ExpenseSplitter()
    splitter.load(DATA_FILE)

    running = True
    while running:
        print_menu()
        choice = input("Choose an option: ").strip()

        if choice == "1":
            name = input("Person's name: ").strip()
            if splitter.add_person(name):
                print(f"Added {name}.")
            else:
                print(f"{name} is already in the group.")
            splitter.save(DATA_FILE)

        elif choice == "2":
            if not splitter.people:
                print("Add at least one person first.")
                continue
            description = input("Expense description: ").strip()
            amount = read_float("Amount: ")
            print(f"Group members: {', '.join(splitter.people)}")
            paid_by = input("Who paid? ").strip()
            split_input = input(
                "Split among (comma-separated names, blank = everyone): "
            ).strip()
            split_among = (
                [p.strip() for p in split_input.split(",")]
                if split_input
                else list(splitter.people)
            )
            try:
                splitter.add_expense(description, amount, paid_by, split_among)
                print("Expense added.")
                splitter.save(DATA_FILE)
            except ValueError as e:
                print(f"Error: {e}")

        elif choice == "3":
            if not splitter.people:
                print("No people added yet.")
            else:
                for p in splitter.people:
                    print(f"- {p}")

        elif choice == "4":
            balances = splitter.net_balances()
            if not balances:
                print("No data yet.")
            for person, balance in balances.items():
                status = "is owed" if balance > 0 else "owes" if balance < 0 else "is settled"
                print(f"{person}: {status} {abs(balance):.2f}")

        elif choice == "5":
            transactions = splitter.simplify_debts()
            if not transactions:
                print("Everyone is settled up! No transactions needed.")
            else:
                print(f"Minimal settle-up plan ({len(transactions)} transaction(s)):")
                for debtor, creditor, amount in transactions:
                    print(f"  {debtor} pays {creditor}: {amount:.2f}")

        elif choice == "6":
            try:
                from visualize import plot_balances
                path = plot_balances(splitter.net_balances())
                print(f"Chart saved to {path}")
            except ImportError as e:
                print(str(e))

        elif choice == "0":
            running = False
            print("Goodbye!")

        else:
            print("Invalid option, try again.")


if __name__ == "__main__":
    main()
