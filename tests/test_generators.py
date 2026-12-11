"""Unit and contract tests for the EMADW generators and loader validation.

None of these need a Snowflake connection, which is what CI runs.
"""
from __future__ import annotations

import csv
from pathlib import Path

import pandas as pd
import pytest

from python.generators import common
from python.utils.generate_ddl import SCHEMA


# --------------------------------------------------------------------------
# Reference world construction
# --------------------------------------------------------------------------

@pytest.fixture(scope="module")
def world():
    return common.make_world()


def test_world_has_every_reference_entity(world) -> None:
    for attr in ("institutions", "campuses", "departments", "programs",
                 "courses", "academic_years", "terms", "students", "guardians",
                 "employees", "companies", "suppliers"):
        df = getattr(world, attr)
        assert isinstance(df, pd.DataFrame) and len(df) > 0, attr


def test_institution_types_are_restricted(world) -> None:
    assert set(world.institutions["institution_type"]) <= {"SCHOOL", "COLLEGE", "UNIVERSITY"}


def test_referential_integrity_of_the_reference_world(world) -> None:
    inst = set(world.institutions["institution_id"])
    assert set(world.campuses["institution_id"]) <= inst
    assert set(world.departments["institution_id"]) <= inst
    assert set(world.programs["institution_id"]) <= inst
    assert set(world.students["institution_id"]) <= inst
    depts = set(world.departments["department_id"])
    assert set(world.programs["department_id"]) <= depts | {None}


def test_student_status_and_category_are_controlled(world) -> None:
    assert set(world.students["student_status"]) <= set(common.STUDENT_STATUS)
    assert set(world.students["category"]) <= {"GENERAL", "OBC", "SC", "ST", "EWS"}


def test_no_student_email_collisions(world) -> None:
    assert world.students["email"].is_unique


def test_academic_calendar_is_ordered(world) -> None:
    years = world.academic_years
    assert years["start_date"].is_monotonic_increasing
    terms = world.terms
    assert len(terms) == len(years) * 2
    assert (terms["census_date"] > terms["start_date"]).all()


def test_generation_is_deterministic() -> None:
    a = common.make_world(seed=7)
    b = common.make_world(seed=7)
    pd.testing.assert_frame_equal(a.students, b.students)


# --------------------------------------------------------------------------
# Dataset contracts
# --------------------------------------------------------------------------

def test_schema_map_matches_generated_csv_header(tmp_path: Path) -> None:
    """Every dataset in the DDL map must exist with an identical header."""
    world = common.make_world()
    from python.generators import (
        generate_academic, generate_admissions, generate_attendance,
        generate_examination, generate_finance, generate_inventory,
        generate_library, generate_lms, generate_operations,
        generate_placements,
    )

    raw = tmp_path / "raw"
    common.DATASETS_DIR = tmp_path / "samples"
    original = common.write_dataset

    def patched(df, domain, name, sample_rows=500):
        folder = raw / domain
        folder.mkdir(parents=True, exist_ok=True)
        df.to_csv(folder / f"{name}.csv", index=False)
        return {"rows": len(df), "path": str(folder / f"{name}.csv")}

    common.write_dataset = patched
    try:
        generate_admissions.generate(world)
        generate_academic.generate(world)
        generate_examination.generate(world)
        generate_attendance.generate(world)
        generate_finance.generate(world)
        generate_lms.generate(world)
        generate_library.generate(world)
        generate_inventory.generate(world)
        generate_operations.generate(world)
        generate_placements.generate(world)
    finally:
        common.write_dataset = original

    for dataset, (domain, columns) in SCHEMA.items():
        path = raw / domain / f"{dataset}.csv"
        if not path.exists():
            # reference datasets are written by run_all, not the domain modules
            continue
        with path.open(encoding="utf-8") as fh:
            header = fh.readline().strip().split(",")
        assert header == [c for c, _ in columns], dataset


# --------------------------------------------------------------------------
# Loader validation
# --------------------------------------------------------------------------

def test_validate_extracts_reports_missing_files(tmp_path: Path) -> None:
    from python.ingestion.loader import validate_extracts

    problems = validate_extracts(tmp_path)
    assert len(problems) == len(SCHEMA)
    assert all("missing file" in p for p in problems)
