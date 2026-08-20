"""
Data models for the Expense Tracker.

Concepts used here (things to learn as you read):
- dataclasses: auto-generates __init__, __repr__, __eq__ for you
- __post_init__: runs validation right after the auto __init__
- dunder methods: __str__ controls how an object prints
- Enum: restricts Category to a fixed, safe set of values
"""

from dataclasses import dataclass, field
from datetime import date
from enum import Enum


class Category(str, Enum):
    """
    A fixed set of allowed categories.
    Inheriting from (str, Enum) means Category.FOOD behaves like a string
    too, which makes it easy to store in SQLite.
    """
    FOOD = "food"
    TRAVEL = "travel"
    BILLS = "bills"
    SHOPPING = "shopping"
    HEALTH = "health"
    OTHER = "other"


@dataclass
class Expense:
    """
    Represents a single expense.

    Using @dataclass instead of writing __init__ manually saves boilerplate,
    but you should still know how to write a class by hand (interviewers
    will ask you to).
    """
    amount: float
    category: Category
    description: str
    expense_date: date = field(default_factory=date.today)
    id: int | None = None  # None until saved to the DB, then SQLite assigns it

    def __post_init__(self):
        # Validation logic — this is why we use a class instead of a dict.
        # A dict can hold anything; this class enforces correctness.
        if self.amount <= 0:
            raise ValueError("Amount must be greater than 0")
        if isinstance(self.category, str):
            # allow passing "food" instead of Category.FOOD for convenience
            self.category = Category(self.category.lower())

    def __str__(self) -> str:
        # Controls what print(expense) shows. Without this, you'd see
        # something like <Expense object at 0x7f...> which is useless.
        return (f"[{self.id}] {self.expense_date} | "
                f"{self.category.value:<10} | ₹{self.amount:>10.2f} | {self.description}")
