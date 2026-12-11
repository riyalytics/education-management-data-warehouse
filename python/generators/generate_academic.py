"""Academic structure: classes (sections) and course registrations (enrolments)."""
from __future__ import annotations

import numpy as np
import pandas as pd

from python.generators.common import World, write_dataset
from python.utils.config import ACADEMIC_YEARS, VOLUMES

DELIVERY_MODES = ("IN_PERSON", "HYBRID", "ONLINE")


def build_classes(world: World) -> pd.DataFrame:
    """One row per course-section-term. Courses run in the last three years."""
    courses = world.courses[world.courses["is_active"]]
    terms = world.terms[world.terms["academic_year"] >= ACADEMIC_YEARS[-3]]
    campuses = world.campuses["campus_id"].to_numpy()
    faculty = world.employees[world.employees["employee_type"] == "FACULTY"]

    rows = []
    cid = 0
    course_arr = courses.to_numpy()
    term_arr = terms.to_numpy()
    faculty_ids = faculty["employee_id"].to_numpy()
    for c_idx in range(len(course_arr)):
        course_id, program_id, dept_id = course_arr[c_idx][0], course_arr[c_idx][1], course_arr[c_idx][2]
        for t_idx in range(len(term_arr)):
            term_id = term_arr[t_idx][0]
            cid += 1
            rows.append((
                f"CLS{cid:06d}",
                course_id,
                term_id,
                str(faculty_ids[int(world.rng.integers(0, len(faculty_ids)))]),
                str(campuses[int(world.rng.integers(0, len(campuses)))]),
                f"SEC{(c_idx % 4) + 1}",
                int(world.rng.choice([30, 40, 60, 90])),
                str(world.rng.choice(DELIVERY_MODES, p=[0.65, 0.22, 0.13])),
                dept_id,
                program_id,
            ))
    return pd.DataFrame(rows, columns=[
        "class_id", "course_id", "term_id", "faculty_employee_id", "campus_id",
        "section_code", "capacity", "delivery_mode", "department_id", "program_id",
    ])


def build_enrolments(world: World) -> pd.DataFrame:
    """Course registrations. Students only enrol in terms from their admission year on."""
    classes = world.classes if hasattr(world, "classes") else None
    if classes is None:
        raise RuntimeError("world.classes must be built before enrolments")

    students = world.students
    terms = world.terms.set_index("term_id")
    class_arr = classes.to_numpy()
    stu_arr = students.to_numpy()

    # Index students by admission year so we only draw plausible candidates.
    by_year: dict[int, np.ndarray] = {}
    for year in ACADEMIC_YEARS:
        idx = np.where(stu_arr[:, 11].astype(int) <= year)[0]
        by_year[year] = idx

    target = VOLUMES.enrolments
    rows = []
    eid = 0
    per_class = max(1, target // len(class_arr))
    while eid < target:
        for c in range(len(class_arr)):
            class_id, course_id, term_id = class_arr[c][0], class_arr[c][1], class_arr[c][2]
            year = int(terms.loc[term_id, "academic_year"])
            pool = by_year.get(year, np.array([], dtype=int))
            if len(pool) == 0:
                continue
            n = int(world.rng.integers(max(5, per_class - 8), per_class + 8))
            picks = world.rng.choice(pool, size=min(n, len(pool)), replace=False)
            for p in picks:
                if eid >= target:
                    break
                eid += 1
                status = str(world.rng.choice(
                    ["ENROLLED", "COMPLETED", "DROPPED", "WITHDRAWN"],
                    p=[0.14, 0.72, 0.08, 0.06]))
                rows.append((
                    f"ENR{eid:07d}",
                    stu_arr[p][0],
                    course_id,
                    class_id,
                    term_id,
                    year,
                    str(world.rng.choice(["M", "F"])) and
                    str(pd.Timestamp(terms.loc[term_id, "start_date"]).date()),
                    status,
                    int(world.rng.integers(2, 5)),
                ))
            if eid >= target:
                break
    return pd.DataFrame(rows, columns=[
        "enrolment_id", "student_id", "course_id", "class_id", "term_id",
        "academic_year", "enrolled_date", "enrolment_status", "credits",
    ])


def generate(world: World) -> dict[str, dict]:
    world.classes = build_classes(world)
    world.enrolments = build_enrolments(world)
    out = {}
    out["classes"] = write_dataset(world.classes, "academic", "classes")
    out["course_registrations"] = write_dataset(
        world.enrolments, "academic", "course_registrations")
    return out
