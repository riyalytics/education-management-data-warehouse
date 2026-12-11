"""Central configuration: paths, volumes and seeds for the EMADW project.

Nothing here is secret. Credentials come from environment variables only.
"""
from __future__ import annotations

import os
from dataclasses import dataclass, field
from pathlib import Path

# ---------------------------------------------------------------------------
# Paths
# ---------------------------------------------------------------------------
ROOT = Path(__file__).resolve().parents[2]
DATASETS_DIR = ROOT / "datasets"
DATA_RAW_DIR = ROOT / "data" / "raw"
LOG_DIR = ROOT / "logs"

# Domain -> dataset folder
DOMAIN_DIRS = {
    "institution": "institution",
    "student": "student",
    "academic": "academic",
    "admissions": "admissions",
    "attendance": "attendance",
    "examination": "examination",
    "finance": "finance",
    "hr": "hr",
    "lms": "lms",
    "library": "library",
    "inventory": "inventory",
    "placements": "placements",
}

# ---------------------------------------------------------------------------
# Volumes (master prompt §5)
# ---------------------------------------------------------------------------
@dataclass(frozen=True)
class Volumes:
    institutions: int = 100
    campuses: int = 150
    departments: int = 500
    programs: int = 1000
    courses: int = 3000
    students: int = 50_000
    guardians: int = 50_000
    applications: int = 60_000
    enrolments: int = 150_000
    attendance: int = 500_000
    examinations: int = 150_000
    fee_transactions: int = 100_000
    lms_activity: int = 200_000
    employees: int = 6_000
    faculty_attendance: int = 120_000
    library_books: int = 20_000
    library_transactions: int = 80_000
    suppliers: int = 400
    inventory_movements: int = 40_000
    hostel_allocations: int = 12_000
    transport_allocations: int = 18_000
    placements: int = 15_000

    def summary(self) -> dict[str, int]:
        return {k: v for k, v in self.__dict__.items()}


VOLUMES = Volumes()

# ---------------------------------------------------------------------------
# Generation settings
# ---------------------------------------------------------------------------
SEED = int(os.environ.get("EMADW_SEED", "42"))

INSTITUTION_TYPES = ("SCHOOL", "COLLEGE", "UNIVERSITY")

ACADEMIC_YEARS = (2021, 2022, 2023, 2024, 2025)

# Indian states/UTs used for realistic demographics
STATES = (
    "Maharashtra", "Karnataka", "Tamil Nadu", "Delhi", "Telangana",
    "Gujarat", "Rajasthan", "West Bengal", "Kerala", "Uttar Pradesh",
    "Madhya Pradesh", "Punjab", "Haryana", "Bihar", "Odisha",
)

# ---------------------------------------------------------------------------
# Snowflake (all from environment; never hardcoded)
# ---------------------------------------------------------------------------
@dataclass(frozen=True)
class SnowflakeConfig:
    account: str
    user: str
    password: str
    role: str
    warehouse: str
    database: str
    schemas: tuple[str, ...] = field(
        default=("RAW", "STAGING", "CORE", "ANALYTICS", "REPORTING", "AUDIT")
    )

    @classmethod
    def from_env(cls) -> "SnowflakeConfig":
        def req(name: str) -> str:
            value = os.environ.get(name)
            if not value:
                raise RuntimeError(
                    f"{name} is not set. Copy .env.example to .env and source it."
                )
            return value

        return cls(
            account=req("SNOWFLAKE_ACCOUNT"),
            user=req("SNOWFLAKE_USER"),
            password=req("SNOWFLAKE_PASSWORD"),
            role=os.environ.get("SNOWFLAKE_ROLE", "EMADW_ROLE"),
            warehouse=os.environ.get("SNOWFLAKE_WAREHOUSE", "EMADW_WH"),
            database=os.environ.get("SNOWFLAKE_DATABASE", "EDUCATION_DW_DEV"),
        )

    def connect(self):
        import snowflake.connector

        return snowflake.connector.connect(
            account=self.account,
            user=self.user,
            password=self.password,
            role=self.role,
            warehouse=self.warehouse,
            database=self.database,
            login_timeout=60,
            network_timeout=120,
            application="emadw",
        )
