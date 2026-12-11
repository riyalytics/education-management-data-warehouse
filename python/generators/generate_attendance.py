"""Attendance: student session attendance and faculty attendance."""
from __future__ import annotations

import numpy as np
import pandas as pd

from python.generators.common import ATTENDANCE_STATUS, World, write_dataset
from python.utils.config import VOLUMES


def build_student_attendance(world: World) -> pd.DataFrame:
    n = VOLUMES.attendance
    enrolments = world.enrolments
    terms = world.terms.set_index("term_id")

    enr = enrolments.to_numpy()
    picks = world.rng.integers(0, len(enr), size=n)

    statuses = world.rng.choice(
        ATTENDANCE_STATUS, size=n, p=[0.82, 0.09, 0.06, 0.03])

    # Session dates fall inside the enrolment's term window.
    term_starts = terms.loc[enr[picks, 4], "start_date"].to_numpy()
    offsets = world.rng.integers(0, 120, size=n)
    session_dates = pd.to_datetime(term_starts) + pd.to_timedelta(offsets, unit="D")

    df = pd.DataFrame({
        "attendance_id": [f"ATT{i + 1:08d}" for i in range(n)],
        "enrolment_id": enr[picks, 0],
        "student_id": enr[picks, 1],
        "class_id": enr[picks, 3],
        "term_id": enr[picks, 4],
        "session_date": session_dates.date,
        "attendance_status": statuses,
    })
    # Deliberate quality defect: a small number of blank statuses (reader outage).
    blank_idx = world.rng.choice(n, size=max(1, n // 500), replace=False)
    df.loc[blank_idx, "attendance_status"] = None
    df["session_number"] = world.rng.integers(1, 16, size=n)
    return df


def build_faculty_attendance(world: World) -> pd.DataFrame:
    n = VOLUMES.faculty_attendance
    faculty = world.employees[world.employees["employee_type"] == "FACULTY"]
    fac = faculty.to_numpy()
    picks = world.rng.integers(0, len(fac), size=n)
    terms = world.terms
    term_starts = pd.to_datetime(terms["start_date"].to_numpy())
    term_pick = world.rng.integers(0, len(terms), size=n)
    dates = term_starts[term_pick] + pd.to_timedelta(
        world.rng.integers(0, 120, size=n), unit="D")

    return pd.DataFrame({
        "faculty_attendance_id": [f"FAT{i + 1:08d}" for i in range(n)],
        "employee_id": fac[picks, 0],
        "attendance_date": dates.date,
        "attendance_status": world.rng.choice(
            ATTENDANCE_STATUS, size=n, p=[0.88, 0.05, 0.05, 0.02]),
        "classes_taken": world.rng.integers(0, 5, size=n),
    })


def generate(world: World) -> dict[str, dict]:
    world.student_attendance = build_student_attendance(world)
    world.faculty_attendance = build_faculty_attendance(world)
    return {
        "student_attendance": write_dataset(
            world.student_attendance, "attendance", "student_attendance"),
        "faculty_attendance": write_dataset(
            world.faculty_attendance, "attendance", "faculty_attendance"),
    }
