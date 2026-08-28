"""Data models for the expense splitter."""

from dataclasses import dataclass, field
from typing import List


@dataclass
class Person:
    name: str

    def __hash__(self):
        return hash(self.name)

    def __eq__(self, other):
        return isinstance(other, Person) and self.name == other.name


@dataclass
class Expense:
    """A single expense: someone paid an amount, split among a list of people."""
    description: str
    amount: float
    paid_by: str
    split_among: List[str] = field(default_factory=list)

    def share_per_person(self) -> float:
        if not self.split_among:
            return 0.0
        return round(self.amount / len(self.split_among), 2)

    def to_dict(self) -> dict:
        return {
            "description": self.description,
            "amount": self.amount,
            "paid_by": self.paid_by,
            "split_among": self.split_among,
        }

    @staticmethod
    def from_dict(data: dict) -> "Expense":
        return Expense(
            description=data["description"],
            amount=data["amount"],
            paid_by=data["paid_by"],
            split_among=data["split_among"],
        )
