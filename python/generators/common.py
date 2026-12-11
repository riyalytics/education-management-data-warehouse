"""Shared reference model for the generators.

All domain generators read from one ``World`` instance, so foreign keys are
consistent across datasets by construction. Pure Python, pandas and Faker;
no database dependency.
"""
from __future__ import annotations

import random
from dataclasses import dataclass, field
from datetime import date, timedelta
from pathlib import Path

import numpy as np
import pandas as pd
from faker import Faker

from python.utils.config import (
    ACADEMIC_YEARS,
    DATASETS_DIR,
    DOMAIN_DIRS,
    INSTITUTION_TYPES,
    SEED,
    STATES,
    VOLUMES,
)

PROGRAM_LEVELS = ("CERTIFICATE", "DIPLOMA", "UG", "PG", "PHD")

PROGRAM_NAMES = {
    "SCHOOL": ["Primary", "Secondary", "Senior Secondary Science",
               "Senior Secondary Commerce", "Senior Secondary Arts"],
    "COLLEGE": ["BCom", "BSc Physics", "BSc Chemistry", "BA Economics",
                "BA English", "BCA", "BBA", "BSc Mathematics"],
    "UNIVERSITY": ["BTech CSE", "BTech ECE", "BTech Mechanical", "MBA",
                   "MCA", "MSc Data Science", "LLB", "BArch", "MCom", "MA Psychology"],
}

COURSE_TOPICS = {
    "SCHOOL": ["Mathematics", "Science", "English", "Social Studies", "Hindi",
               "Computer Basics", "Physical Education", "Art"],
    "COLLEGE": ["Financial Accounting", "Microeconomics", "Organic Chemistry",
                "Data Structures", "Business Law", "Statistics", "Communication",
                "Marketing", "Linear Algebra", "Programming in C"],
    "UNIVERSITY": ["Machine Learning", "Database Systems", "Operating Systems",
                   "Digital Signal Processing", "Thermodynamics", "Corporate Finance",
                   "Strategic Management", "Cloud Computing", "Compiler Design",
                   "Research Methodology"],
}

DEPARTMENT_NAMES = {
    "SCHOOL": ["Science", "Commerce", "Arts", "Languages", "Mathematics"],
    "COLLEGE": ["Commerce", "Physics", "Chemistry", "Economics", "English",
                "Computer Applications", "Management", "Mathematics"],
    "UNIVERSITY": ["Computer Science", "Electronics", "Mechanical Engineering",
                   "Management Studies", "Law", "Architecture", "Commerce",
                   "Psychology", "Mathematics", "Data Science"],
}

DESIGNATIONS = {
    "SCHOOL": ["Principal", "Vice Principal", "Teacher", "Assistant Teacher", "Counsellor"],
    "COLLEGE": ["Principal", "Professor", "Associate Professor", "Assistant Professor", "Lecturer"],
    "UNIVERSITY": ["Vice Chancellor", "Dean", "Professor", "Associate Professor",
                   "Assistant Professor", "Research Fellow"],
}

FEE_TYPES = ("TUITION", "ADMISSION", "EXAMINATION", "HOSTEL", "TRANSPORT",
             "LIBRARY", "LAB", "DEVELOPMENT")

PAYMENT_MODES = ("UPI", "NETBANKING", "CARD", "DD", "CASH", "CHEQUE")

EXAM_TYPES = ("INTERNAL", "MIDTERM", "END_SEMESTER", "PRACTICAL", "VIVA")

LMS_ACTIVITY_TYPES = ("VIDEO_WATCH", "ASSIGNMENT_SUBMIT", "QUIZ_ATTEMPT",
                      "READING", "DISCUSSION_POST", "LIVE_SESSION")

BOOK_CATEGORIES = ("TEXTBOOK", "REFERENCE", "JOURNAL", "FICTION",
                   "COMPETITION", "MAGAZINE")

ASSET_CATEGORIES = ("IT_EQUIPMENT", "FURNITURE", "LAB_EQUIPMENT",
                    "LAB_CONSUMABLE", "SPORTS", "VEHICLE")

STUDENT_STATUS = ("ACTIVE", "GRADUATED", "DROPOUT", "SUSPENDED", "TRANSFERRED")

APPLICATION_STATUS = ("ENQUIRY", "APPLIED", "SHORTLISTED", "INTERVIEWED",
                      "OFFERED", "ADMITTED", "REJECTED")

ENROLMENT_STATUS = ("ENROLLED", "COMPLETED", "DROPPED", "WITHDRAWN")

ATTENDANCE_STATUS = ("PRESENT", "ABSENT", "LATE", "EXCUSED")

PLACEMENT_STATUS = ("APPLIED", "SHORTLISTED", "INTERVIEWED", "OFFERED",
                    "ACCEPTED", "REJECTED")


@dataclass
class World:
    """The generated universe shared by all domain generators."""

    rng: np.random.Generator
    fake: Faker
    institutions: pd.DataFrame = field(default_factory=pd.DataFrame)
    campuses: pd.DataFrame = field(default_factory=pd.DataFrame)
    departments: pd.DataFrame = field(default_factory=pd.DataFrame)
    programs: pd.DataFrame = field(default_factory=pd.DataFrame)
    courses: pd.DataFrame = field(default_factory=pd.DataFrame)
    academic_years: pd.DataFrame = field(default_factory=pd.DataFrame)
    terms: pd.DataFrame = field(default_factory=pd.DataFrame)
    students: pd.DataFrame = field(default_factory=pd.DataFrame)
    guardians: pd.DataFrame = field(default_factory=pd.DataFrame)
    employees: pd.DataFrame = field(default_factory=pd.DataFrame)
    companies: pd.DataFrame = field(default_factory=pd.DataFrame)
    suppliers: pd.DataFrame = field(default_factory=pd.DataFrame)

    def ids(self, df: pd.DataFrame, column: str) -> np.ndarray:
        return df[column].to_numpy()


def make_world(seed: int = SEED) -> World:
    """Build and return the fully populated reference world."""
    rng = np.random.default_rng(seed)
    random.seed(seed)
    fake = Faker("en_IN")
    Faker.seed(seed)
    world = World(rng=rng, fake=fake)

    world.institutions = _build_institutions(world)
    world.campuses = _build_campuses(world)
    world.departments = _build_departments(world)
    world.programs = _build_programs(world)
    world.courses = _build_courses(world)
    world.academic_years, world.terms = _build_calendar(world)
    world.students = _build_students(world)
    world.guardians = _build_guardians(world)
    world.employees = _build_employees(world)
    world.companies = _build_companies(world)
    world.suppliers = _build_suppliers(world)
    return world


# ---------------------------------------------------------------------------
# Reference dimensions
# ---------------------------------------------------------------------------

def _build_institutions(world: World) -> pd.DataFrame:
    n = VOLUMES.institutions
    types = np.array(INSTITUTION_TYPES)
    # Weighted so universities are rarer than schools, as in reality.
    type_choice = world.rng.choice(types, size=n, p=[0.55, 0.30, 0.15])
    rows = []
    for i in range(n):
        itype = type_choice[i]
        state = world.rng.choice(STATES)
        city = world.fake.city()
        base = {"SCHOOL": "Public School", "COLLEGE": "College",
                "UNIVERSITY": "University"}[itype]
        rows.append((
            f"INST{i + 1:04d}",
            f"{city} {base}",
            itype,
            state,
            city,
            int(world.rng.integers(1950, 2020)),
            f"{state} Board" if itype == "SCHOOL" else f"{city} University",
            bool(world.rng.random() > 0.05),
        ))
    return pd.DataFrame(rows, columns=[
        "institution_id", "institution_name", "institution_type", "state",
        "city", "established_year", "affiliation", "is_active",
    ])


def _build_campuses(world: World) -> pd.DataFrame:
    inst = world.institutions
    rows = []
    for i in range(VOLUMES.campuses):
        parent = inst.iloc[int(world.rng.integers(0, len(inst)))]
        rows.append((
            f"CMP{i + 1:04d}",
            parent["institution_id"],
            f"{parent['city']} Campus {i % 3 + 1}",
            world.fake.street_address(),
            parent["city"],
            parent["state"],
            int(world.rng.integers(200, 5000)),
        ))
    return pd.DataFrame(rows, columns=[
        "campus_id", "institution_id", "campus_name", "address", "city",
        "state", "capacity",
    ])


def _build_departments(world: World) -> pd.DataFrame:
    inst = world.institutions
    rows = []
    for i in range(VOLUMES.departments):
        parent = inst.iloc[int(world.rng.integers(0, len(inst)))]
        names = DEPARTMENT_NAMES[parent["institution_type"]]
        dept = names[i % len(names)]
        rows.append((
            f"DEPT{i + 1:05d}",
            parent["institution_id"],
            dept,
            f"Faculty of {dept}",
            int(world.rng.integers(1, 60)),
        ))
    return pd.DataFrame(rows, columns=[
        "department_id", "institution_id", "department_name",
        "faculty_name", "headcount_budget",
    ])


def _build_programs(world: World) -> pd.DataFrame:
    inst = world.institutions
    dept = world.departments
    dept_by_inst = dept.groupby("institution_id")["department_id"].apply(list).to_dict()
    rows = []
    for i in range(VOLUMES.programs):
        parent = inst.iloc[int(world.rng.integers(0, len(inst)))]
        itype = parent["institution_type"]
        name = PROGRAM_NAMES[itype][i % len(PROGRAM_NAMES[itype])]
        choices = dept_by_inst.get(parent["institution_id"], [])
        dept_id = choices[i % len(choices)] if choices else None
        level = ("UG" if itype == "COLLEGE" else
                 "CERTIFICATE" if itype == "SCHOOL" else
                 PROGRAM_LEVELS[int(world.rng.integers(2, 5))])
        rows.append((
            f"PRG{i + 1:05d}",
            parent["institution_id"],
            dept_id,
            f"{name}",
            level,
            int(world.rng.integers(1, 5)),
            int(world.rng.integers(60, 200)),
            bool(world.rng.random() > 0.05),
        ))
    return pd.DataFrame(rows, columns=[
        "program_id", "institution_id", "department_id", "program_name",
        "program_level", "duration_years", "total_credits", "is_active",
    ])


def _build_courses(world: World) -> pd.DataFrame:
    programs = world.programs
    inst_by_id = world.institutions.set_index("institution_id")
    rows = []
    for i in range(VOLUMES.courses):
        program = programs.iloc[int(world.rng.integers(0, len(programs)))]
        itype = inst_by_id.loc[program["institution_id"], "institution_type"]
        topics = COURSE_TOPICS[itype]
        topic = topics[i % len(topics)]
        semester = int(world.rng.integers(1, 9))
        rows.append((
            f"CRS{i + 1:05d}",
            program["program_id"],
            program["department_id"],
            f"{topic[:3].upper()}{semester}{i % 900 + 100}",
            f"{topic} {semester}",
            int(world.rng.integers(2, 5)),
            semester,
            bool(world.rng.random() > 0.04),
        ))
    return pd.DataFrame(rows, columns=[
        "course_id", "program_id", "department_id", "course_code",
        "course_name", "credits", "semester_number", "is_active",
    ])


def _build_calendar(world: World) -> tuple[pd.DataFrame, pd.DataFrame]:
    ay_rows, term_rows = [], []
    for idx, year in enumerate(ACADEMIC_YEARS):
        ay_id = f"AY{year}"
        start = date(year, 6, 1)
        end = date(year + 1, 5, 31)
        ay_rows.append((
            ay_id, f"{year}-{str(year + 1)[-2:]}", start, end,
            year == ACADEMIC_YEARS[-1],
        ))
        for t_idx, (tname, t_start, t_end) in enumerate((
            ("Semester 1", date(year, 6, 1), date(year, 12, 20)),
            ("Semester 2", date(year + 1, 1, 5), date(year + 1, 5, 31)),
        )):
            term_rows.append((
                f"{ay_id}_T{t_idx + 1}", ay_id, tname, t_start, t_end,
                t_start + timedelta(days=21), year,
            ))
    ay = pd.DataFrame(ay_rows, columns=[
        "academic_year_id", "year_label", "start_date", "end_date", "is_current",
    ])
    terms = pd.DataFrame(term_rows, columns=[
        "term_id", "academic_year_id", "term_name", "start_date", "end_date",
        "census_date", "academic_year",
    ])
    return ay, terms


def _build_students(world: World) -> pd.DataFrame:
    n = VOLUMES.students
    inst = world.institutions
    campuses = world.campuses
    programs = world.programs
    inst_type = inst.set_index("institution_id")["institution_type"]

    # People are distributed across institutions proportionally to type.
    inst_ids = inst["institution_id"].to_numpy()
    inst_weights = inst["institution_type"].map(
        {"SCHOOL": 0.55, "COLLEGE": 0.30, "UNIVERSITY": 0.15}
    ).to_numpy()
    inst_weights = inst_weights / inst_weights.sum()

    campus_by_inst = campuses.groupby("institution_id")["campus_id"].apply(list).to_dict()
    program_by_inst = programs.groupby("institution_id")["program_id"].apply(list).to_dict()

    chosen_inst = world.rng.choice(inst_ids, size=n, p=inst_weights)
    first = [world.fake.first_name() for _ in range(n)]
    last = [world.fake.last_name() for _ in range(n)]

    rows = []
    for i in range(n):
        iid = chosen_inst[i]
        camp_list = campus_by_inst.get(iid) or [None]
        prog_list = program_by_inst.get(iid) or [None]
        itype = inst_type.loc[iid]
        admission_year = int(world.rng.choice(ACADEMIC_YEARS))
        # Realistic lifecycle: older cohorts more likely to have graduated.
        age_years = ACADEMIC_YEARS[-1] - admission_year
        if age_years >= 4:
            status = world.rng.choice(
                STUDENT_STATUS, p=[0.35, 0.50, 0.09, 0.03, 0.03])
        elif age_years >= 2:
            status = world.rng.choice(
                STUDENT_STATUS, p=[0.70, 0.12, 0.12, 0.03, 0.03])
        else:
            status = world.rng.choice(
                STUDENT_STATUS, p=[0.85, 0.02, 0.09, 0.02, 0.02])
        rows.append((
            f"STU{i + 1:06d}",
            iid,
            camp_list[int(world.rng.integers(0, len(camp_list)))],
            prog_list[int(world.rng.integers(0, len(prog_list)))],
            first[i],
            last[i],
            str(world.rng.choice(["M", "F", "O"], p=[0.52, 0.46, 0.02])),
            date(int(world.rng.integers(1995, 2015)), int(world.rng.integers(1, 13)),
                 int(world.rng.integers(1, 28))),
            f"{first[i].lower()}.{last[i].lower()}{i}@student.example.edu.in",
            f"9{world.rng.integers(100000000, 999999999)}",
            str(world.rng.choice(STATES)),
            admission_year,
            status,
            str(world.rng.choice(["GENERAL", "OBC", "SC", "ST", "EWS"],
                                 p=[0.45, 0.27, 0.16, 0.08, 0.04])),
            itype,
        ))
    return pd.DataFrame(rows, columns=[
        "student_id", "institution_id", "campus_id", "program_id",
        "first_name", "last_name", "gender", "date_of_birth", "email",
        "phone", "state", "admission_year", "student_status", "category",
        "institution_type",
    ])


def _build_guardians(world: World) -> pd.DataFrame:
    students = world.students
    n = min(VOLUMES.guardians, len(students))
    rows = []
    for i in range(n):
        stu = students.iloc[i]
        rows.append((
            f"GRD{i + 1:06d}",
            stu["student_id"],
            f"{world.fake.first_name()} {stu['last_name']}",
            str(world.rng.choice(["FATHER", "MOTHER", "GUARDIAN"],
                                 p=[0.55, 0.40, 0.05])),
            f"9{world.rng.integers(100000000, 999999999)}",
            f"guardian{i}@example.com",
            str(world.rng.choice(["SALARIED", "SELF_EMPLOYED", "BUSINESS",
                                  "GOVERNMENT", "RETIRED"])),
        ))
    return pd.DataFrame(rows, columns=[
        "guardian_id", "student_id", "guardian_name", "relation", "phone",
        "email", "occupation",
    ])


def _build_employees(world: World) -> pd.DataFrame:
    n = VOLUMES.employees
    inst = world.institutions
    dept = world.departments
    dept_by_inst = dept.groupby("institution_id")["department_id"].apply(list).to_dict()
    inst_ids = inst["institution_id"].to_numpy()
    rows = []
    for i in range(n):
        iid = inst_ids[int(world.rng.integers(0, len(inst_ids)))]
        itype = inst.set_index("institution_id").loc[iid, "institution_type"]
        choices = dept_by_inst.get(iid) or [None]
        designation = DESIGNATIONS[itype][
            int(world.rng.integers(0, len(DESIGNATIONS[itype])))]
        is_faculty = designation not in ("Principal", "Vice Principal",
                                         "Counsellor", "Vice Chancellor")
        rows.append((
            f"EMP{i + 1:06d}",
            iid,
            choices[int(world.rng.integers(0, len(choices)))],
            world.fake.first_name(),
            world.fake.last_name(),
            designation,
            "FACULTY" if is_faculty else "ADMIN",
            str(world.rng.choice(["FULL_TIME", "PART_TIME", "CONTRACT"],
                                 p=[0.75, 0.15, 0.10])),
            date(int(world.rng.integers(2000, 2024)), int(world.rng.integers(1, 13)),
                 int(world.rng.integers(1, 28))),
            float(np.round(world.rng.uniform(28000, 180000), 2)),
            str(world.rng.choice(["ACTIVE", "RESIGNED", "ON_LEAVE"],
                                 p=[0.88, 0.08, 0.04])),
        ))
    return pd.DataFrame(rows, columns=[
        "employee_id", "institution_id", "department_id", "first_name",
        "last_name", "designation", "employee_type", "employment_type",
        "hire_date", "monthly_salary", "employee_status",
    ])


def _build_companies(world: World) -> pd.DataFrame:
    rows = []
    for i in range(250):
        rows.append((
            f"CMPY{i + 1:04d}",
            f"{world.fake.company()}",
            str(world.rng.choice(["IT_SERVICES", "PRODUCT", "BANKING",
                                  "CONSULTING", "MANUFACTURING", "EDTECH"])),
            world.fake.city(),
            str(world.rng.choice(["STARTUP", "MID", "LARGE", "MNC"])),
        ))
    return pd.DataFrame(rows, columns=[
        "company_id", "company_name", "industry", "city", "company_size",
    ])


def _build_suppliers(world: World) -> pd.DataFrame:
    rows = []
    for i in range(VOLUMES.suppliers):
        rows.append((
            f"SUP{i + 1:05d}",
            world.fake.company(),
            str(world.rng.choice(["IT_EQUIPMENT", "FURNITURE", "LAB_EQUIPMENT",
                                  "STATIONERY", "TRANSPORT"])),
            world.fake.city(),
            str(world.rng.choice(STATES)),
            str(world.rng.choice(["ACTIVE", "INACTIVE"], p=[0.9, 0.1])),
        ))
    return pd.DataFrame(rows, columns=[
        "supplier_id", "supplier_name", "category", "city", "state", "status",
    ])


# ---------------------------------------------------------------------------
# Output helpers
# ---------------------------------------------------------------------------

def write_dataset(df: pd.DataFrame, domain: str, name: str,
                  sample_rows: int = 500) -> dict[str, int]:
    """Write the full extract to data/raw and a committed sample to datasets/.

    The full datasets are git-ignored (they are large and reproducible); the
    sample under datasets/ is what reviewers browse on GitHub.
    """
    from python.utils.config import DATA_RAW_DIR

    folder = DOMAIN_DIRS[domain]
    full_dir = DATA_RAW_DIR / folder
    full_dir.mkdir(parents=True, exist_ok=True)
    full_path = full_dir / f"{name}.csv"
    df.to_csv(full_path, index=False)

    sample_dir = DATASETS_DIR / folder
    sample_dir.mkdir(parents=True, exist_ok=True)
    df.head(sample_rows).to_csv(sample_dir / f"{name}.csv", index=False)

    return {"rows": len(df), "path": str(full_path)}
