"""Placements and alumni outcomes."""
from __future__ import annotations

import numpy as np
import pandas as pd

from python.generators.common import PLACEMENT_STATUS, World, write_dataset
from python.utils.config import VOLUMES


def build_placement_applications(world: World) -> pd.DataFrame:
    n = VOLUMES.placements
    students = world.students
    # Only students who have graduated or are in their final year are plausible.
    eligible = students[students["student_status"].isin(["GRADUATED", "ACTIVE"])]
    stu = eligible.to_numpy()
    companies = world.companies.to_numpy()

    picks = world.rng.integers(0, len(stu), size=n)
    comp = world.rng.integers(0, len(companies), size=n)
    status = world.rng.choice(
        PLACEMENT_STATUS, size=n, p=[0.30, 0.18, 0.16, 0.14, 0.14, 0.08])

    offered = np.isin(status, ["OFFERED", "ACCEPTED"])
    package = np.where(offered, np.round(world.rng.uniform(3.0, 28.0, size=n), 2), np.nan)

    applied = pd.to_datetime("2023-08-01") + pd.to_timedelta(
        world.rng.integers(0, 700, size=n), unit="D")

    return pd.DataFrame({
        "placement_id": [f"PLC{i + 1:07d}" for i in range(n)],
        "student_id": stu[picks, 0],
        "institution_id": stu[picks, 1],
        "program_id": stu[picks, 3],
        "company_id": companies[comp, 0],
        "company_name": companies[comp, 1],
        "industry": companies[comp, 2],
        "job_role": world.rng.choice(
            ["Software Engineer", "Data Analyst", "Business Analyst",
             "Consultant", "Graduate Trainee", "Operations Associate"], size=n),
        "application_date": applied.date,
        "placement_status": status,
        "package_lpa": package,
        "offer_date": np.where(
            offered, (applied + pd.to_timedelta(45, unit="D")).date, None),
    })


def generate(world: World) -> dict[str, dict]:
    world.placement_applications = build_placement_applications(world)
    return {
        "placement_applications": write_dataset(
            world.placement_applications, "placements", "placement_applications"),
    }
