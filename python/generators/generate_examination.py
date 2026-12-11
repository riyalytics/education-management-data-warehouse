"""Examinations and results: exam schedule plus per-enrolment marks and grades."""
from __future__ import annotations

import numpy as np
import pandas as pd

from python.generators.common import EXAM_TYPES, World, write_dataset
from python.utils.config import VOLUMES

GRADE_BANDS = [
    (90, "O", 10.0), (80, "A+", 9.0), (70, "A", 8.0), (60, "B+", 7.0),
    (50, "B", 6.0), (40, "C", 5.0), (0, "F", 0.0),
]


def _grade(score: float) -> tuple[str, float, str]:
    for threshold, grade, points in GRADE_BANDS:
        if score >= threshold:
            return grade, points, ("FAIL" if grade == "F" else "PASS")
    return "F", 0.0, "FAIL"


def build_exam_schedule(world: World) -> pd.DataFrame:
    terms = world.terms
    courses = world.courses
    rows, i = [], 0
    for _, term in terms.iterrows():
        for exam_type in EXAM_TYPES:
            for _, course in courses.head(120).iterrows():
                i += 1
                rows.append((
                    f"EXM{i:06d}",
                    course["course_id"],
                    term["term_id"],
                    exam_type,
                    pd.to_datetime(term["end_date"]) - pd.Timedelta(
                        days=int(world.rng.integers(1, 20))),
                    100,
                    120,
                ))
    return pd.DataFrame(rows, columns=[
        "exam_id", "course_id", "term_id", "exam_type", "exam_date",
        "max_marks", "duration_minutes",
    ])


def build_exam_results(world: World) -> pd.DataFrame:
    n = VOLUMES.examinations
    enrolments = world.enrolments[world.enrolments["enrolment_status"] != "DROPPED"]
    enr = enrolments.to_numpy()
    picks = world.rng.integers(0, len(enr), size=n)

    # Score distribution centred around 68 with a realistic tail.
    scores = np.clip(world.rng.normal(68, 15, size=n), 0, 100)
    # A small slice of impossible scores, injected for quality testing.
    bad = world.rng.choice(n, size=max(1, n // 2000), replace=False)
    scores[bad] = world.rng.choice([-5.0, 150.0], size=len(bad))

    grades = [_grade(float(s)) for s in np.clip(scores, 0, 100)]
    df = pd.DataFrame({
        "exam_result_id": [f"RES{i + 1:08d}" for i in range(n)],
        "enrolment_id": enr[picks, 0],
        "student_id": enr[picks, 1],
        "course_id": enr[picks, 2],
        "term_id": enr[picks, 4],
        "exam_type": world.rng.choice(EXAM_TYPES, size=n),
        "marks_obtained": np.round(scores, 2),
        "max_marks": 100,
        "grade": [g[0] for g in grades],
        "grade_points": [g[1] for g in grades],
        "result_status": [g[2] for g in grades],
    })
    df["exam_date"] = pd.to_datetime(
        world.terms.set_index("term_id").loc[df["term_id"], "end_date"].to_numpy()
    ) - pd.to_timedelta(world.rng.integers(1, 20, size=n), unit="D")
    df["exam_date"] = df["exam_date"].dt.date
    return df


def generate(world: World) -> dict[str, dict]:
    world.exam_schedule = build_exam_schedule(world)
    world.exam_results = build_exam_results(world)
    return {
        "exam_schedule": write_dataset(world.exam_schedule, "examination", "exam_schedule"),
        "exam_results": write_dataset(world.exam_results, "examination", "exam_results"),
    }
