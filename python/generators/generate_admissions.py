"""CRM and admissions: campaigns, applications and their conversion funnel."""
from __future__ import annotations

import numpy as np
import pandas as pd

from python.generators.common import APPLICATION_STATUS, World, write_dataset
from python.utils.config import ACADEMIC_YEARS, VOLUMES

CAMPAIGNS = ("SEARCH_ADS", "SOCIAL_MEDIA", "REFERRAL", "EDUCATION_FAIR",
             "WALK_IN", "ALUMNI", "AGENT", "ORGANIC")

SOURCES = ("WEBSITE", "PHONE", "WALK_IN", "AGENT", "PARTNER_PORTAL")


def build_campaigns(world: World) -> pd.DataFrame:
    rows = []
    i = 0
    for year in ACADEMIC_YEARS:
        for campaign in CAMPAIGNS:
            i += 1
            rows.append((
                f"CAP{i:04d}",
                f"{campaign.title()} {year}",
                campaign,
                year,
                float(np.round(world.rng.uniform(50_000, 900_000), 2)),
                int(world.rng.integers(1, 12)),
            ))
    return pd.DataFrame(rows, columns=[
        "campaign_id", "campaign_name", "channel", "academic_year", "budget",
        "duration_weeks",
    ])


def build_applications(world: World) -> pd.DataFrame:
    n = VOLUMES.applications
    programs = world.programs
    campaigns = world.campaigns
    rows = []
    for i in range(n):
        program = programs.iloc[int(world.rng.integers(0, len(programs)))]
        year = int(world.rng.choice(ACADEMIC_YEARS))
        campaign = campaigns[campaigns["academic_year"] == year].iloc[
            int(world.rng.integers(0, len(campaigns[campaigns["academic_year"] == year])))]
        # Funnel that narrows realistically toward admission.
        status = str(world.rng.choice(
            APPLICATION_STATUS,
            p=[0.28, 0.27, 0.14, 0.10, 0.09, 0.07, 0.05]))
        applied_day = int(world.rng.integers(1, 365))
        rows.append((
            f"APP{i + 1:07d}",
            world.fake.first_name(),
            world.fake.last_name(),
            program["institution_id"],
            program["program_id"],
            campaign["campaign_id"],
            str(world.rng.choice(SOURCES)),
            year,
            pd.Timestamp(f"{year}-01-01") + pd.Timedelta(days=applied_day),
            status,
            float(np.round(world.rng.uniform(35, 100), 2)),
            bool(world.rng.random() < 0.72),
            None if status not in ("ADMITTED",) else
            pd.Timestamp(f"{year}-07-15") + pd.Timedelta(days=int(world.rng.integers(0, 20))),
        ))
    return pd.DataFrame(rows, columns=[
        "application_id", "applicant_first_name", "applicant_last_name",
        "institution_id", "program_id", "campaign_id", "application_source",
        "academic_year", "applied_date", "application_status",
        "entrance_score", "eligibility_verified", "admission_date",
    ])


def generate(world: World) -> dict[str, dict]:
    world.campaigns = build_campaigns(world)
    world.applications = build_applications(world)
    return {
        "campaigns": write_dataset(world.campaigns, "admissions", "campaigns"),
        "applications": write_dataset(world.applications, "admissions", "applications"),
    }
