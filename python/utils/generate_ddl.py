"""Emit the RAW-layer DDL from a single declarative column map.

Keeping the type map in one place guarantees the Snowflake tables, the loader
and the CSVs stay in lockstep.
"""
from __future__ import annotations

from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]

# dataset -> (domain folder, [(column, snowflake_type)])
SCHEMA: dict[str, tuple[str, list[tuple[str, str]]]] = {
    "institutions": ("institution", [
        ("institution_id", "VARCHAR(16)"), ("institution_name", "VARCHAR(255)"),
        ("institution_type", "VARCHAR(16)"), ("state", "VARCHAR(64)"),
        ("city", "VARCHAR(64)"), ("established_year", "NUMBER(4,0)"),
        ("affiliation", "VARCHAR(128)"), ("is_active", "BOOLEAN")]),
    "campuses": ("institution", [
        ("campus_id", "VARCHAR(16)"), ("institution_id", "VARCHAR(16)"),
        ("campus_name", "VARCHAR(128)"), ("address", "VARCHAR(255)"),
        ("city", "VARCHAR(64)"), ("state", "VARCHAR(64)"),
        ("capacity", "NUMBER(8,0)")]),
    "departments": ("academic", [
        ("department_id", "VARCHAR(16)"), ("institution_id", "VARCHAR(16)"),
        ("department_name", "VARCHAR(128)"), ("faculty_name", "VARCHAR(128)"),
        ("headcount_budget", "NUMBER(6,0)")]),
    "programs": ("academic", [
        ("program_id", "VARCHAR(16)"), ("institution_id", "VARCHAR(16)"),
        ("department_id", "VARCHAR(16)"), ("program_name", "VARCHAR(128)"),
        ("program_level", "VARCHAR(16)"), ("duration_years", "NUMBER(2,0)"),
        ("total_credits", "NUMBER(4,0)"), ("is_active", "BOOLEAN")]),
    "courses": ("academic", [
        ("course_id", "VARCHAR(16)"), ("program_id", "VARCHAR(16)"),
        ("department_id", "VARCHAR(16)"), ("course_code", "VARCHAR(32)"),
        ("course_name", "VARCHAR(128)"), ("credits", "NUMBER(2,0)"),
        ("semester_number", "NUMBER(2,0)"), ("is_active", "BOOLEAN")]),
    "academic_years": ("academic", [
        ("academic_year_id", "VARCHAR(16)"), ("year_label", "VARCHAR(16)"),
        ("start_date", "DATE"), ("end_date", "DATE"), ("is_current", "BOOLEAN")]),
    "terms": ("academic", [
        ("term_id", "VARCHAR(32)"), ("academic_year_id", "VARCHAR(16)"),
        ("term_name", "VARCHAR(32)"), ("start_date", "DATE"), ("end_date", "DATE"),
        ("census_date", "DATE"), ("academic_year", "NUMBER(4,0)")]),
    "students": ("student", [
        ("student_id", "VARCHAR(16)"), ("institution_id", "VARCHAR(16)"),
        ("campus_id", "VARCHAR(16)"), ("program_id", "VARCHAR(16)"),
        ("first_name", "VARCHAR(64)"), ("last_name", "VARCHAR(64)"),
        ("gender", "VARCHAR(4)"), ("date_of_birth", "DATE"),
        ("email", "VARCHAR(255)"), ("phone", "VARCHAR(20)"),
        ("state", "VARCHAR(64)"), ("admission_year", "NUMBER(4,0)"),
        ("student_status", "VARCHAR(16)"), ("category", "VARCHAR(16)"),
        ("institution_type", "VARCHAR(16)")]),
    "guardians": ("student", [
        ("guardian_id", "VARCHAR(16)"), ("student_id", "VARCHAR(16)"),
        ("guardian_name", "VARCHAR(128)"), ("relation", "VARCHAR(16)"),
        ("phone", "VARCHAR(20)"), ("email", "VARCHAR(255)"),
        ("occupation", "VARCHAR(32)")]),
    "employees": ("hr", [
        ("employee_id", "VARCHAR(16)"), ("institution_id", "VARCHAR(16)"),
        ("department_id", "VARCHAR(16)"), ("first_name", "VARCHAR(64)"),
        ("last_name", "VARCHAR(64)"), ("designation", "VARCHAR(64)"),
        ("employee_type", "VARCHAR(16)"), ("employment_type", "VARCHAR(16)"),
        ("hire_date", "DATE"), ("monthly_salary", "NUMBER(12,2)"),
        ("employee_status", "VARCHAR(16)")]),
    "companies": ("placements", [
        ("company_id", "VARCHAR(16)"), ("company_name", "VARCHAR(255)"),
        ("industry", "VARCHAR(32)"), ("city", "VARCHAR(64)"),
        ("company_size", "VARCHAR(16)")]),
    "suppliers": ("inventory", [
        ("supplier_id", "VARCHAR(16)"), ("supplier_name", "VARCHAR(255)"),
        ("category", "VARCHAR(32)"), ("city", "VARCHAR(64)"),
        ("state", "VARCHAR(64)"), ("status", "VARCHAR(16)")]),
    "campaigns": ("admissions", [
        ("campaign_id", "VARCHAR(16)"), ("campaign_name", "VARCHAR(128)"),
        ("channel", "VARCHAR(32)"), ("academic_year", "NUMBER(4,0)"),
        ("budget", "NUMBER(14,2)"), ("duration_weeks", "NUMBER(3,0)")]),
    "applications": ("admissions", [
        ("application_id", "VARCHAR(16)"), ("applicant_first_name", "VARCHAR(64)"),
        ("applicant_last_name", "VARCHAR(64)"), ("institution_id", "VARCHAR(16)"),
        ("program_id", "VARCHAR(16)"), ("campaign_id", "VARCHAR(16)"),
        ("application_source", "VARCHAR(32)"), ("academic_year", "NUMBER(4,0)"),
        ("applied_date", "DATE"), ("application_status", "VARCHAR(16)"),
        ("entrance_score", "NUMBER(6,2)"), ("eligibility_verified", "BOOLEAN"),
        ("admission_date", "DATE")]),
    "classes": ("academic", [
        ("class_id", "VARCHAR(16)"), ("course_id", "VARCHAR(16)"),
        ("term_id", "VARCHAR(32)"), ("faculty_employee_id", "VARCHAR(16)"),
        ("campus_id", "VARCHAR(16)"), ("section_code", "VARCHAR(8)"),
        ("capacity", "NUMBER(5,0)"), ("delivery_mode", "VARCHAR(16)"),
        ("department_id", "VARCHAR(16)"), ("program_id", "VARCHAR(16)")]),
    "course_registrations": ("academic", [
        ("enrolment_id", "VARCHAR(16)"), ("student_id", "VARCHAR(16)"),
        ("course_id", "VARCHAR(16)"), ("class_id", "VARCHAR(16)"),
        ("term_id", "VARCHAR(32)"), ("academic_year", "NUMBER(4,0)"),
        ("enrolled_date", "DATE"), ("enrolment_status", "VARCHAR(16)"),
        ("credits", "NUMBER(2,0)")]),
    "exam_schedule": ("examination", [
        ("exam_id", "VARCHAR(16)"), ("course_id", "VARCHAR(16)"),
        ("term_id", "VARCHAR(32)"), ("exam_type", "VARCHAR(16)"),
        ("exam_date", "DATE"), ("max_marks", "NUMBER(5,0)"),
        ("duration_minutes", "NUMBER(4,0)")]),
    "exam_results": ("examination", [
        ("exam_result_id", "VARCHAR(16)"), ("enrolment_id", "VARCHAR(16)"),
        ("student_id", "VARCHAR(16)"), ("course_id", "VARCHAR(16)"),
        ("term_id", "VARCHAR(32)"), ("exam_type", "VARCHAR(16)"),
        ("marks_obtained", "NUMBER(6,2)"), ("max_marks", "NUMBER(5,0)"),
        ("grade", "VARCHAR(4)"), ("grade_points", "NUMBER(4,2)"),
        ("result_status", "VARCHAR(8)"), ("exam_date", "DATE")]),
    "student_attendance": ("attendance", [
        ("attendance_id", "VARCHAR(16)"), ("enrolment_id", "VARCHAR(16)"),
        ("student_id", "VARCHAR(16)"), ("class_id", "VARCHAR(16)"),
        ("term_id", "VARCHAR(32)"), ("session_date", "DATE"),
        ("attendance_status", "VARCHAR(16)"), ("session_number", "NUMBER(3,0)")]),
    "faculty_attendance": ("attendance", [
        ("faculty_attendance_id", "VARCHAR(16)"), ("employee_id", "VARCHAR(16)"),
        ("attendance_date", "DATE"), ("attendance_status", "VARCHAR(16)"),
        ("classes_taken", "NUMBER(2,0)")]),
    "fee_structures": ("finance", [
        ("fee_structure_id", "VARCHAR(16)"), ("program_id", "VARCHAR(16)"),
        ("institution_id", "VARCHAR(16)"), ("fee_type", "VARCHAR(32)"),
        ("amount", "NUMBER(12,2)"), ("frequency", "VARCHAR(16)")]),
    "fee_transactions": ("finance", [
        ("fee_transaction_id", "VARCHAR(16)"), ("student_id", "VARCHAR(16)"),
        ("institution_id", "VARCHAR(16)"), ("term_id", "VARCHAR(32)"),
        ("academic_year", "NUMBER(4,0)"), ("fee_type", "VARCHAR(32)"),
        ("amount_due", "NUMBER(12,2)"), ("amount_paid", "NUMBER(12,2)"),
        ("scholarship_amount", "NUMBER(12,2)"),
        ("outstanding_amount", "NUMBER(12,2)"), ("payment_mode", "VARCHAR(16)"),
        ("transaction_date", "DATE"), ("payment_status", "VARCHAR(16)"),
        ("receipt_number", "VARCHAR(32)")]),
    "scholarships": ("finance", [
        ("scholarship_id", "VARCHAR(16)"), ("student_id", "VARCHAR(16)"),
        ("institution_id", "VARCHAR(16)"), ("scholarship_type", "VARCHAR(32)"),
        ("amount", "NUMBER(12,2)"), ("academic_year", "NUMBER(4,0)"),
        ("status", "VARCHAR(16)")]),
    "lms_activity": ("lms", [
        ("lms_activity_id", "VARCHAR(16)"), ("student_id", "VARCHAR(16)"),
        ("course_id", "VARCHAR(16)"), ("class_id", "VARCHAR(16)"),
        ("term_id", "VARCHAR(32)"), ("activity_type", "VARCHAR(32)"),
        ("activity_date", "DATE"), ("duration_minutes", "NUMBER(8,1)"),
        ("completion_flag", "BOOLEAN"), ("score", "NUMBER(6,2)")]),
    "library_books": ("library", [
        ("book_id", "VARCHAR(16)"), ("category", "VARCHAR(32)"),
        ("title", "VARCHAR(255)"), ("author", "VARCHAR(128)"),
        ("isbn", "VARCHAR(32)"), ("campus_id", "VARCHAR(16)"),
        ("total_copies", "NUMBER(4,0)"), ("published_year", "NUMBER(4,0)")]),
    "library_transactions": ("library", [
        ("library_transaction_id", "VARCHAR(16)"), ("book_id", "VARCHAR(16)"),
        ("student_id", "VARCHAR(16)"), ("campus_id", "VARCHAR(16)"),
        ("issue_date", "DATE"), ("due_date", "DATE"), ("return_date", "DATE"),
        ("is_returned", "BOOLEAN"), ("overdue_days", "NUMBER(6,0)"),
        ("fine_amount", "NUMBER(10,2)")]),
    "inventory_items": ("inventory", [
        ("item_id", "VARCHAR(16)"), ("item_name", "VARCHAR(128)"),
        ("category", "VARCHAR(32)"), ("campus_id", "VARCHAR(16)"),
        ("supplier_id", "VARCHAR(16)"), ("quantity_on_hand", "NUMBER(8,0)"),
        ("reorder_level", "NUMBER(6,0)"), ("unit_cost", "NUMBER(12,2)")]),
    "inventory_movements": ("inventory", [
        ("movement_id", "VARCHAR(16)"), ("item_id", "VARCHAR(16)"),
        ("campus_id", "VARCHAR(16)"), ("supplier_id", "VARCHAR(16)"),
        ("movement_type", "VARCHAR(16)"), ("quantity", "NUMBER(8,0)"),
        ("unit_cost", "NUMBER(12,2)"), ("movement_value", "NUMBER(14,2)"),
        ("movement_date", "DATE"), ("purchase_order_ref", "VARCHAR(32)")]),
    "hostel_allocations": ("placements", [
        ("hostel_allocation_id", "VARCHAR(16)"), ("student_id", "VARCHAR(16)"),
        ("institution_id", "VARCHAR(16)"), ("campus_id", "VARCHAR(16)"),
        ("block_name", "VARCHAR(8)"), ("room_number", "VARCHAR(16)"),
        ("bed_code", "VARCHAR(8)"), ("allocated_from", "DATE"),
        ("allocated_to", "DATE"), ("monthly_fee", "NUMBER(10,2)"),
        ("occupancy_status", "VARCHAR(16)")]),
    "transport_allocations": ("placements", [
        ("transport_allocation_id", "VARCHAR(16)"), ("student_id", "VARCHAR(16)"),
        ("institution_id", "VARCHAR(16)"), ("route_code", "VARCHAR(8)"),
        ("vehicle_type", "VARCHAR(16)"), ("stop_name", "VARCHAR(64)"),
        ("allocated_from", "DATE"), ("allocated_to", "DATE"),
        ("monthly_fee", "NUMBER(10,2)"), ("is_active", "BOOLEAN")]),
    "placement_applications": ("placements", [
        ("placement_id", "VARCHAR(16)"), ("student_id", "VARCHAR(16)"),
        ("institution_id", "VARCHAR(16)"), ("program_id", "VARCHAR(16)"),
        ("company_id", "VARCHAR(16)"), ("company_name", "VARCHAR(255)"),
        ("industry", "VARCHAR(32)"), ("job_role", "VARCHAR(64)"),
        ("application_date", "DATE"), ("placement_status", "VARCHAR(16)"),
        ("package_lpa", "NUMBER(10,2)"), ("offer_date", "DATE")]),
}

AUDIT_COLUMNS = [
    ("_load_batch_id", "VARCHAR(64)"),
    ("_source_file", "VARCHAR(512)"),
    ("_loaded_at", "TIMESTAMP_NTZ"),
    ("_is_deleted", "BOOLEAN DEFAULT FALSE"),
]


def build_sql() -> str:
    lines = [
        "-- =====================================================================",
        "-- EMADW | RAW layer tables",
        "-- Generated from python/utils/generate_ddl.py — do not hand-edit.",
        "-- Every table carries ingestion audit columns so lineage is traceable.",
        "-- =====================================================================",
        "",
        "USE DATABASE EDUCATION_DW_DEV;",
        "USE SCHEMA RAW;",
        "",
    ]
    for table, (domain, columns) in SCHEMA.items():
        lines.append(f"-- Source domain: {domain}")
        lines.append(f"CREATE TABLE IF NOT EXISTS RAW.{table.upper()} (")
        parts = [f"    {c} {t}" for c, t in columns]
        parts += [f"    {c} {t}" for c, t in AUDIT_COLUMNS]
        lines.append(",\n".join(parts))
        lines.append(");")
        lines.append("")
    return "\n".join(lines)


if __name__ == "__main__":
    out = ROOT / "snowflake" / "03_raw_tables" / "01_create_raw_tables.sql"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(build_sql(), encoding="utf-8")
    print(f"wrote {out} ({len(SCHEMA)} tables)")
