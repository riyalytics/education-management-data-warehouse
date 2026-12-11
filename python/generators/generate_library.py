"""Library: book master and issue/return transactions."""
from __future__ import annotations

import numpy as np
import pandas as pd

from python.generators.common import BOOK_CATEGORIES, World, write_dataset
from python.utils.config import VOLUMES


def build_books(world: World) -> pd.DataFrame:
    n = VOLUMES.library_books
    campuses = world.campuses["campus_id"].to_numpy()
    rows = []
    for i in range(n):
        rows.append((
            f"BK{i + 1:06d}",
            str(world.rng.choice(BOOK_CATEGORIES)),
            f"{world.fake.catch_phrase()}",
            world.fake.name(),
            f"978-{int(world.rng.integers(0, 10**9)):09d}",
            str(campuses[int(world.rng.integers(0, len(campuses)))]),
            int(world.rng.integers(1, 12)),
            int(world.rng.integers(1995, 2025)),
        ))
    return pd.DataFrame(rows, columns=[
        "book_id", "category", "title", "author", "isbn", "campus_id",
        "total_copies", "published_year",
    ])


def build_library_transactions(world: World, books: pd.DataFrame) -> pd.DataFrame:
    n = VOLUMES.library_transactions
    students = world.students.to_numpy()
    book_arr = books.to_numpy()

    s_pick = world.rng.integers(0, len(students), size=n)
    b_pick = world.rng.integers(0, len(book_arr), size=n)

    issue = pd.to_datetime("2023-01-01") + pd.to_timedelta(
        world.rng.integers(0, 1000, size=n), unit="D")
    loan_days = world.rng.integers(7, 45, size=n)
    due = issue + pd.to_timedelta(loan_days, unit="D")
    returned = due + pd.to_timedelta(world.rng.integers(-10, 40, size=n), unit="D")
    is_returned = world.rng.random(n) < 0.86

    overdue_days = np.where(is_returned,
                            np.maximum((returned - due).days, 0),
                            np.maximum((pd.Timestamp("2025-12-31") - due).days, 0))
    fine = np.round(np.maximum(overdue_days, 0) * 2.0, 2)

    return pd.DataFrame({
        "library_transaction_id": [f"LIB{i + 1:08d}" for i in range(n)],
        "book_id": book_arr[b_pick, 0],
        "student_id": students[s_pick, 0],
        "campus_id": book_arr[b_pick, 5],
        "issue_date": issue.date,
        "due_date": due.date,
        "return_date": np.where(is_returned, returned.date, None),
        "is_returned": is_returned,
        "overdue_days": overdue_days,
        "fine_amount": fine,
    })


def generate(world: World) -> dict[str, dict]:
    world.library_books = build_books(world)
    world.library_transactions = build_library_transactions(world, world.library_books)
    return {
        "library_books": write_dataset(world.library_books, "library", "library_books"),
        "library_transactions": write_dataset(
            world.library_transactions, "library", "library_transactions"),
    }
