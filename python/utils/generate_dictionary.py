"""Generate the data dictionary from the single source of truth.

Columns come from python/utils/generate_ddl.SCHEMA, so the dictionary can
never drift from the actual tables.
"""
from __future__ import annotations

from pathlib import Path

from python.utils.config import ROOT
from python.utils.generate_ddl import SCHEMA

FACT_GRAINS = {
    "FACT_ADMISSIONS": ("One row per admission application", "application_id"),
    "FACT_ENROLMENT": ("One row per course registration", "enrolment_id"),
    "FACT_ATTENDANCE": ("One row per attendance event", "attendance_id"),
    "FACT_EXAM_RESULTS": ("One row per exam result", "exam_result_id"),
    "FACT_STUDENT_PERFORMANCE": ("One row per student per term", "student_id + term_id"),
    "FACT_FEE_TRANSACTIONS": ("One row per fee transaction", "fee_transaction_id"),
    "FACT_LMS_ACTIVITY": ("One row per LMS activity event", "lms_activity_id"),
    "FACT_LIBRARY_TRANSACTIONS": ("One row per book issue", "library_transaction_id"),
    "FACT_FACULTY_ATTENDANCE": ("One row per faculty attendance record", "faculty_attendance_id"),
    "FACT_INVENTORY_MOVEMENTS": ("One row per stock movement", "movement_id"),
    "FACT_PLACEMENTS": ("One row per placement application", "placement_id"),
    "FACT_HOSTEL_OCCUPANCY": ("One row per hostel allocation", "hostel_allocation_id"),
    "FACT_TRANSPORT_USAGE": ("One row per transport allocation", "transport_allocation_id"),
}

DIMS = {
    "DIM_INSTITUTION": "Institution master (school, college, university). Type 1.",
    "DIM_CAMPUS": "Campus belonging to an institution. Type 1.",
    "DIM_DEPARTMENT": "Academic department within an institution. Type 1.",
    "DIM_PROGRAM": "Degree / programme offered by a department. Type 1.",
    "DIM_COURSE": "Course within a programme. Type 1.",
    "DIM_ACADEMIC_YEAR": "Academic year with start and end dates. Type 1.",
    "DIM_STUDENT": "Student master. Type 2 — programme, status, category and campus are tracked.",
    "DIM_EMPLOYEE": "All employees. Type 1.",
    "DIM_FACULTY": "Conformed subset of DIM_EMPLOYEE where employee_type = FACULTY.",
    "DIM_CLASS": "Course section delivered in a term by a faculty member.",
    "DIM_EXAM": "Scheduled examination per course and term.",
    "DIM_DATE": "Generated calendar spine, 2019-01-01 to 2028-12-31.",
    "DIM_FEE_TYPE": "Fee category lookup with description.",
    "DIM_PAYMENT_METHOD": "Payment mode with channel classification.",
    "DIM_LIBRARY_BOOK": "Book master with category and copies.",
    "DIM_SUPPLIER": "Procurement supplier master.",
}


def build() -> str:
    parts = [
        "# Data Dictionary — EMADW",
        "",
        "Generated from `python/utils/generate_ddl.py`, which is the single",
        "source of truth for column names and types.",
        "",
        "---",
        "",
        "## 1. RAW layer",
        "",
        "All RAW tables carry four audit columns:",
        "",
        "| Column | Type | Meaning |",
        "|---|---|---|",
        "| `_load_batch_id` | VARCHAR(64) | Identifier of the load batch |",
        "| `_source_file` | VARCHAR(512) | Absolute path of the CSV loaded |",
        "| `_loaded_at` | TIMESTAMP_NTZ | When the row was loaded |",
        "| `_is_deleted` | BOOLEAN | Soft-delete flag (reserved) |",
        "",
    ]
    for dataset, (domain, columns) in SCHEMA.items():
        parts += [
            f"### `RAW.{dataset.upper()}`",
            "",
            f"Source domain: **{domain}**. {len(columns)} business columns.",
            "",
            "| Column | Type |",
            "|---|---|",
        ]
        parts += [f"| `{c}` | {t} |" for c, t in columns]
        parts.append("")

    parts += ["---", "", "## 2. CORE dimensions", "",
              "| Dimension | Description |", "|---|---|"]
    parts += [f"| `CORE.{name}` | {desc} |" for name, desc in DIMS.items()]

    parts += ["", "---", "", "## 3. CORE facts", "",
              "Every fact declares its grain explicitly. There are no",
              "many-to-many relationships between facts.", "",
              "| Fact | Grain | Business key |", "|---|---|---|"]
    parts += [f"| `CORE.{name}` | {grain} | `{key}` |"
              for name, (grain, key) in FACT_GRAINS.items()]

    parts += [
        "",
        "---",
        "",
        "## 4. Surrogate keys",
        "",
        "| Pattern | Example | Used in |",
        "|---|---|---|",
        "| `MD5(natural_key)` | `MD5(institution_id)` | All Type 1 dimensions |",
        "| `dbt_scd_id` | snapshot-generated hash | `DIM_STUDENT` (SCD2) |",
        "| `TO_NUMBER(TO_CHAR(date,'YYYYMMDD'))` | `20240615` | `DIM_DATE`, all date foreign keys |",
        "",
        "Surrogate keys are deterministic: rebuilding the warehouse reproduces",
        "exactly the same key values, which keeps BI extracts stable across",
        "refreshes.",
        "",
        "---",
        "",
        "## 5. Measured columns",
        "",
        "| Fact | Additive measures | Non-additive / derived |",
        "|---|---|---|",
        "| `FACT_ENROLMENT` | `enrolment_count`, `active_enrolment_count`, `earned_credits` | `dropout_count` (semi-additive) |",
        "| `FACT_ATTENDANCE` | `session_count`, `present_count`, `absent_count` | attendance rate (ratio) |",
        "| `FACT_EXAM_RESULTS` | `pass_count`, `fail_count` | `score_pct`, `grade_points` |",
        "| `FACT_FEE_TRANSACTIONS` | `amount_due`, `amount_paid`, `scholarship_amount` | `outstanding_amount` (snapshot) |",
        "| `FACT_PLACEMENTS` | `application_count`, `offer_count` | `package_lpa` (non-additive) |",
        "| `FACT_LMS_ACTIVITY` | `activity_count`, `duration_minutes` | completion rate |",
        "",
    ]
    return "\n".join(parts)


if __name__ == "__main__":
    out = ROOT / "documentation" / "data_dictionary.md"
    out.write_text(build(), encoding="utf-8")
    print(f"wrote {out}")
