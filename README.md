# Expense Tracker (CLI)

A command-line expense tracker built with Python and SQLite. Built as a
foundational project to practice OOP, decorators, context managers, and
testing before moving to full backend development.

## Features
- Add, list, delete, and summarize expenses by category
- SQLite persistence (no external DB setup required)
- Input validation via a custom `Expense` model
- Every command is logged (timestamp, args, execution time) via a custom decorator
- Full pytest test suite

## Tech Stack
- Python 3.12
- SQLite3 (stdlib)
- argparse for the CLI
- pytest for testing

## Setup
```bash
git clone <your-repo-url>
cd expense_tracker
pip install -r requirements.txt   # only needed for pytest
```

## Usage
```bash
# Add an expense
python3 -m expense_tracker.cli add 250 food "Lunch with team"

# List all expenses
python3 -m expense_tracker.cli list

# List by category
python3 -m expense_tracker.cli list --category food

# Delete an expense by id
python3 -m expense_tracker.cli delete 1

# Show spending summary by category
python3 -m expense_tracker.cli summary
```

## Running Tests
```bash
python3 -m pytest tests/ -v
```

## Project Structure
```
expense_tracker/
├── expense_tracker/
│   ├── models.py        # Expense & Category (OOP, validation)
│   ├── db.py             # SQLite data access layer
│   ├── logger_utils.py    # custom logging decorator
│   └── cli.py             # argparse CLI entry point
├── tests/
│   └── test_expense.py
└── README.md
```

## What This Project Demonstrates
- Object-oriented design (dataclasses, enums, validation)
- Decorators and closures
- Context managers for resource handling
- Parameterized SQL (SQL-injection safe)
- Test-driven development with pytest fixtures
