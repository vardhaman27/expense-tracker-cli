"""
Tests for the expense tracker.

Concepts used here:
- pytest fixtures: reusable setup code, injected into test functions by
  naming them as a parameter
- tmp_path: a pytest built-in fixture giving each test a throwaway temp
  directory, so tests never touch your real expenses.db
- pytest.raises: assert that an exception is thrown
"""

import pytest

from expense_tracker.db import add_expense, delete_expense, init_db, list_expenses, total_by_category
from expense_tracker.models import Category, Expense


@pytest.fixture
def db_path(tmp_path):
    """A fresh, isolated SQLite file for every single test."""
    path = tmp_path / "test.db"
    init_db(str(path))
    return str(path)


class TestExpenseModel:
    def test_creates_valid_expense(self):
        e = Expense(amount=100.0, category="food", description="Coffee")
        assert e.amount == 100.0
        assert e.category == Category.FOOD

    def test_rejects_zero_or_negative_amount(self):
        with pytest.raises(ValueError):
            Expense(amount=0, category="food", description="bad")
        with pytest.raises(ValueError):
            Expense(amount=-50, category="food", description="bad")

    def test_string_category_normalizes_to_enum(self):
        e = Expense(amount=10, category="FOOD", description="test")
        assert e.category == Category.FOOD


class TestDatabase:
    def test_add_and_list_expense(self, db_path):
        e = Expense(amount=250, category="food", description="Lunch")
        saved = add_expense(e, db_path=db_path)
        assert saved.id is not None

        results = list_expenses(db_path=db_path)
        assert len(results) == 1
        assert results[0].description == "Lunch"

    def test_filter_by_category(self, db_path):
        add_expense(Expense(amount=100, category="food", description="a"), db_path=db_path)
        add_expense(Expense(amount=200, category="travel", description="b"), db_path=db_path)

        food_only = list_expenses(category="food", db_path=db_path)
        assert len(food_only) == 1
        assert food_only[0].category == Category.FOOD

    def test_delete_expense(self, db_path):
        saved = add_expense(Expense(amount=50, category="bills", description="x"), db_path=db_path)
        assert delete_expense(saved.id, db_path=db_path) is True
        assert delete_expense(999, db_path=db_path) is False  # non-existent id
        assert list_expenses(db_path=db_path) == []

    def test_total_by_category(self, db_path):
        add_expense(Expense(amount=100, category="food", description="a"), db_path=db_path)
        add_expense(Expense(amount=50, category="food", description="b"), db_path=db_path)
        add_expense(Expense(amount=300, category="travel", description="c"), db_path=db_path)

        totals = total_by_category(db_path=db_path)
        assert totals["food"] == 150
        assert totals["travel"] == 300
