"""
Database layer — all SQLite interaction lives here, isolated from the CLI
and business logic. This separation is called a "repository pattern" and
it's exactly what you'll do later with SQLAlchemy in the FastAPI project.

Concepts used here:
- contextlib.contextmanager: build a `with` block without writing a full
  class with __enter__/__exit__
- parameterized SQL queries (never string-format SQL — SQL injection risk)
"""

import sqlite3
from contextlib import contextmanager
from datetime import date

from .models import Category, Expense

DB_PATH = "expenses.db"


@contextmanager
def get_connection(db_path: str = DB_PATH):
    """
    Usage:
        with get_connection() as conn:
            conn.execute(...)
    The connection is guaranteed to close even if an exception happens
    inside the `with` block — that's the whole point of a context manager.
    """
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row  # lets us access columns by name
    try:
        yield conn
        conn.commit()
    finally:
        conn.close()


def init_db(db_path: str = DB_PATH) -> None:
    """Creates the expenses table if it doesn't already exist."""
    with get_connection(db_path) as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS expenses (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                amount REAL NOT NULL,
                category TEXT NOT NULL,
                description TEXT NOT NULL,
                expense_date TEXT NOT NULL
            )
        """)


def add_expense(expense: Expense, db_path: str = DB_PATH) -> Expense:
    with get_connection(db_path) as conn:
        cursor = conn.execute(
            "INSERT INTO expenses (amount, category, description, expense_date) "
            "VALUES (?, ?, ?, ?)",
            (expense.amount, expense.category.value, expense.description,
             expense.expense_date.isoformat()),
        )
        expense.id = cursor.lastrowid
        return expense


def list_expenses(category: str | None = None, db_path: str = DB_PATH) -> list[Expense]:
    with get_connection(db_path) as conn:
        if category:
            rows = conn.execute(
                "SELECT * FROM expenses WHERE category = ? ORDER BY expense_date DESC",
                (category.lower(),),
            ).fetchall()
        else:
            rows = conn.execute(
                "SELECT * FROM expenses ORDER BY expense_date DESC"
            ).fetchall()
        return [_row_to_expense(r) for r in rows]


def delete_expense(expense_id: int, db_path: str = DB_PATH) -> bool:
    with get_connection(db_path) as conn:
        cursor = conn.execute("DELETE FROM expenses WHERE id = ?", (expense_id,))
        return cursor.rowcount > 0


def total_by_category(db_path: str = DB_PATH) -> dict[str, float]:
    with get_connection(db_path) as conn:
        rows = conn.execute(
            "SELECT category, SUM(amount) as total FROM expenses GROUP BY category"
        ).fetchall()
        return {r["category"]: r["total"] for r in rows}


def _row_to_expense(row: sqlite3.Row) -> Expense:
    return Expense(
        id=row["id"],
        amount=row["amount"],
        category=Category(row["category"]),
        description=row["description"],
        expense_date=date.fromisoformat(row["expense_date"]),
    )
