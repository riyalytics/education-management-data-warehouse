"""Finance: fee structures, fee transactions and scholarships."""
from __future__ import annotations

import numpy as np
import pandas as pd

from python.generators.common import (
    FEE_TYPES,
    PAYMENT_MODES,
    World,
    write_dataset,
)
from python.utils.config import VOLUMES

FEE_BY_TYPE = {
    "TUITION": (25000, 180000),
    "ADMISSION": (5000, 25000),
    "EXAMINATION": (1000, 5000),
    "HOSTEL": (30000, 90000),
    "TRANSPORT": (12000, 40000),
    "LIBRARY": (500, 3000),
    "LAB": (2000, 12000),
    "DEVELOPMENT": (3000, 15000),
}


def build_fee_structures(world: World) -> pd.DataFrame:
    programs = world.programs
    programs = programs[programs["institution_id"].notna()]
    rows, i = [], 0
    for _, p in programs.head(300).iterrows():
        for fee_type in FEE_TYPES:
            lo, hi = FEE_BY_TYPE[fee_type]
            i += 1
            rows.append((
                f"FST{i:06d}",
                p["program_id"],
                p["institution_id"],
                fee_type,
                float(np.round(world.rng.uniform(lo, hi), 2)),
                str(world.rng.choice(["PER_YEAR", "PER_TERM", "ONE_TIME"])),
            ))
    return pd.DataFrame(rows, columns=[
        "fee_structure_id", "program_id", "institution_id", "fee_type",
        "amount", "frequency",
    ])


def build_fee_transactions(world: World) -> pd.DataFrame:
    n = VOLUMES.fee_transactions
    students = world.students.to_numpy()
    terms = world.terms
    term_arr = terms.to_numpy()

    s_pick = world.rng.integers(0, len(students), size=n)
    t_pick = world.rng.integers(0, len(term_arr), size=n)
    fee_types = world.rng.choice(FEE_TYPES, size=n,
                                 p=[0.42, 0.08, 0.10, 0.12, 0.10, 0.04, 0.08, 0.06])

    amounts = np.array([
        np.round(world.rng.uniform(*FEE_BY_TYPE[ft]), 2) for ft in fee_types
    ])

    # Collection behaviour: most students pay most of what they owe.
    paid_ratio = np.clip(world.rng.beta(5, 2, size=n), 0, 1)
    paid = np.round(amounts * paid_ratio, 2)
    # Scholarship / concession adjustments on a slice of rows.
    scholarship = np.where(world.rng.random(n) < 0.18,
                           np.round(amounts * world.rng.uniform(0.1, 0.5, n), 2), 0.0)

    status = np.where(paid >= amounts, "PAID",
                      np.where(paid > 0, "PARTIAL", "PENDING"))

    posted = pd.to_datetime(term_arr[t_pick, 3]) + pd.to_timedelta(
        world.rng.integers(0, 150, size=n), unit="D")

    df = pd.DataFrame({
        "fee_transaction_id": [f"FEE{i + 1:08d}" for i in range(n)],
        "student_id": students[s_pick, 0],
        "institution_id": students[s_pick, 1],
        "term_id": term_arr[t_pick, 0],
        "academic_year": term_arr[t_pick, 6],
        "fee_type": fee_types,
        "amount_due": amounts,
        "amount_paid": paid,
        "scholarship_amount": scholarship,
        "outstanding_amount": np.round(amounts - paid - scholarship, 2),
        "payment_mode": world.rng.choice(PAYMENT_MODES, size=n,
                                         p=[0.34, 0.22, 0.16, 0.08, 0.12, 0.08]),
        "transaction_date": posted.date,
        "payment_status": status,
        "receipt_number": [f"RCP{int(v):09d}" for v in world.rng.integers(1, 10**8, size=n)],
    })

    # Deliberate quality defects for the governance layer to catch.
    neg = world.rng.choice(n, size=max(1, n // 4000), replace=False)
    df.loc[neg, "amount_paid"] = -np.abs(df.loc[neg, "amount_paid"])
    df.loc[neg, "payment_status"] = "REFUNDED"
    dup = world.rng.choice(n, size=max(1, n // 5000), replace=False)
    df.loc[dup, "receipt_number"] = df.loc[dup[0], "receipt_number"]
    return df


def build_scholarships(world: World) -> pd.DataFrame:
    students = world.students
    n = max(1, len(students) // 6)
    pick = world.rng.choice(len(students), size=n, replace=False)
    rows = []
    for j, idx in enumerate(pick):
        stu = students.iloc[int(idx)]
        rows.append((
            f"SCH{j + 1:06d}",
            stu["student_id"],
            stu["institution_id"],
            str(world.rng.choice(["MERIT", "NEED_BASED", "SPORTS", "MINORITY",
                                  "GOVERNMENT"], p=[0.35, 0.30, 0.10, 0.15, 0.10])),
            float(np.round(world.rng.uniform(5000, 90000), 2)),
            int(world.rng.choice([2021, 2022, 2023, 2024, 2025])),
            str(world.rng.choice(["APPROVED", "DISBURSED", "PENDING"],
                                 p=[0.25, 0.65, 0.10])),
        ))
    return pd.DataFrame(rows, columns=[
        "scholarship_id", "student_id", "institution_id", "scholarship_type",
        "amount", "academic_year", "status",
    ])


def generate(world: World) -> dict[str, dict]:
    world.fee_structures = build_fee_structures(world)
    world.fee_transactions = build_fee_transactions(world)
    world.scholarships = build_scholarships(world)
    return {
        "fee_structures": write_dataset(world.fee_structures, "finance", "fee_structures"),
        "fee_transactions": write_dataset(world.fee_transactions, "finance", "fee_transactions"),
        "scholarships": write_dataset(world.scholarships, "finance", "scholarships"),
    }
