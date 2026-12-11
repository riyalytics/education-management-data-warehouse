"""Learning management system activity log."""
from __future__ import annotations

import numpy as np
import pandas as pd

from python.generators.common import LMS_ACTIVITY_TYPES, World, write_dataset
from python.utils.config import VOLUMES


def build_lms_activity(world: World) -> pd.DataFrame:
    n = VOLUMES.lms_activity
    enrolments = world.enrolments
    enr = enrolments.to_numpy()
    picks = world.rng.integers(0, len(enr), size=n)

    terms = world.terms.set_index("term_id")
    starts = terms.loc[enr[picks, 4], "start_date"].to_numpy()
    dates = pd.to_datetime(starts) + pd.to_timedelta(
        world.rng.integers(0, 140, size=n), unit="D")

    activity = world.rng.choice(
        LMS_ACTIVITY_TYPES, size=n, p=[0.34, 0.14, 0.12, 0.22, 0.08, 0.10])

    df = pd.DataFrame({
        "lms_activity_id": [f"LMS{i + 1:08d}" for i in range(n)],
        "student_id": enr[picks, 1],
        "course_id": enr[picks, 2],
        "class_id": enr[picks, 3],
        "term_id": enr[picks, 4],
        "activity_type": activity,
        "activity_date": dates.date,
        "duration_minutes": np.clip(
            world.rng.normal(28, 18, size=n), 1, 240).round(1),
        "completion_flag": world.rng.random(n) < 0.74,
    })
    # Assessment score only makes sense for quiz/assignment activity.
    is_assessed = np.isin(activity, ["QUIZ_ATTEMPT", "ASSIGNMENT_SUBMIT"])
    df["score"] = np.where(
        is_assessed, np.clip(world.rng.normal(72, 14, size=n), 0, 100).round(2), np.nan)
    return df


def generate(world: World) -> dict[str, dict]:
    world.lms_activity = build_lms_activity(world)
    return {"lms_activity": write_dataset(world.lms_activity, "lms", "lms_activity")}
