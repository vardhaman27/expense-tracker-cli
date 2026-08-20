"""
A custom decorator that logs every command: what was called, with what
arguments, how long it took, and whether it succeeded.

Why write your own instead of just using print()?
- Decorators let you add this behavior to ANY function without touching
  that function's code (separation of concerns).
- This is exactly how frameworks like Flask/FastAPI route decorators,
  or @pytest.fixture, work under the hood.
"""

import functools
import logging
import time

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
)
logger = logging.getLogger("expense_tracker")


def log_command(func):
    """
    A decorator. `func` is the function being wrapped (e.g. add_expense).
    `@functools.wraps(func)` preserves func's name/docstring for debugging —
    always use it, forgetting it is a common interview gotcha.
    """
    @functools.wraps(func)
    def wrapper(*args, **kwargs):
        start = time.time()
        logger.info(f"Running '{func.__name__}' args={args} kwargs={kwargs}")
        try:
            result = func(*args, **kwargs)
            elapsed = time.time() - start
            logger.info(f"'{func.__name__}' completed in {elapsed:.4f}s")
            return result
        except Exception as e:
            logger.error(f"'{func.__name__}' failed: {e}")
            raise  # re-raise so the caller still sees the error
    return wrapper
