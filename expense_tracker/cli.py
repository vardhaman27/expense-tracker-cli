"""
Command-line interface. This is the entry point users interact with.

Concepts used here:
- argparse subparsers: how real CLI tools (git, docker, pip) implement
  `tool <command> [options]` style interfaces
- *args, **kwargs get used implicitly via the decorator on each command
"""

import argparse
from datetime import date

from .db import add_expense, delete_expense, init_db, list_expenses, total_by_category
from .logger_utils import log_command
from .models import Category, Expense


@log_command
def cmd_add(args):
    expense = Expense(
        amount=args.amount,
        category=args.category,
        description=args.description,
        expense_date=date.fromisoformat(args.date) if args.date else date.today(),
    )
    saved = add_expense(expense)
    print(f"Added: {saved}")


@log_command
def cmd_list(args):
    expenses = list_expenses(category=args.category)
    if not expenses:
        print("No expenses found.")
        return
    for e in expenses:
        print(e)
    print(f"\nTotal shown: ₹{sum(e.amount for e in expenses):.2f}")


@log_command
def cmd_delete(args):
    if delete_expense(args.id):
        print(f"Deleted expense #{args.id}")
    else:
        print(f"No expense found with id {args.id}")


@log_command
def cmd_summary(args):
    totals = total_by_category()
    if not totals:
        print("No expenses yet.")
        return
    print("Spending by category:")
    for cat, total in sorted(totals.items(), key=lambda x: -x[1]):
        print(f"  {cat:<10} ₹{total:.2f}")
    print(f"  {'TOTAL':<10} ₹{sum(totals.values()):.2f}")


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="expense-tracker", description="Track your expenses from the CLI")
    subparsers = parser.add_subparsers(dest="command", required=True)

    add_p = subparsers.add_parser("add", help="Add a new expense")
    add_p.add_argument("amount", type=float)
    add_p.add_argument("category", choices=[c.value for c in Category])
    add_p.add_argument("description")
    add_p.add_argument("--date", help="YYYY-MM-DD, defaults to today")
    add_p.set_defaults(func=cmd_add)

    list_p = subparsers.add_parser("list", help="List expenses")
    list_p.add_argument("--category", choices=[c.value for c in Category], default=None)
    list_p.set_defaults(func=cmd_list)

    del_p = subparsers.add_parser("delete", help="Delete an expense by id")
    del_p.add_argument("id", type=int)
    del_p.set_defaults(func=cmd_delete)

    summary_p = subparsers.add_parser("summary", help="Show totals by category")
    summary_p.set_defaults(func=cmd_summary)

    return parser


def main():
    init_db()
    parser = build_parser()
    args = parser.parse_args()
    args.func(args)


if __name__ == "__main__":
    main()
