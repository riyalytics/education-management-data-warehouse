"""Generate the dbt staging models from the shared RAW column map.

Staging is uniform by nature: one view per RAW table, columns cast to their
final types, obvious duplicates removed, and a small number of derived flags.
Generating it from python/utils/generate_ddl.SCHEMA guarantees the model list
and column names can never drift from the tables and the CSVs.
"""
from __future__ import annotations

from pathlib import Path

from python.utils.generate_ddl import SCHEMA

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "dbt" / "models" / "staging"

# dataset -> (business key, extra derived SQL lines)
DERIVED: dict[str, tuple[str, list[tuple[str, str]]]] = {
    "students": ("student_id", [
        ("full_name", "first_name || ' ' || last_name"),
        ("is_active", "student_status = 'ACTIVE'"),
    ]),
    "employees": ("employee_id", [
        ("full_name", "first_name || ' ' || last_name"),
        ("is_active", "employee_status = 'ACTIVE'"),
    ]),
    "applications": ("application_id", [
        ("is_admitted", "application_status = 'ADMITTED'"),
    ]),
    "course_registrations": ("enrolment_id", [
        ("is_active_enrolment", "enrolment_status IN ('ENROLLED', 'COMPLETED')"),
    ]),
    "exam_results": ("exam_result_id", [
        ("score_pct", "ROUND(marks_obtained / NULLIF(max_marks, 0) * 100, 2)"),
        ("is_pass", "result_status = 'PASS'"),
    ]),
    "student_attendance": ("attendance_id", [
        ("is_present", "attendance_status = 'PRESENT'"),
    ]),
    "fee_transactions": ("fee_transaction_id", [
        ("is_paid", "payment_status = 'PAID'"),
        ("collection_pct", "ROUND(amount_paid / NULLIF(amount_due, 0) * 100, 2)"),
    ]),
    "faculty_attendance": ("faculty_attendance_id", [
        ("is_present", "attendance_status = 'PRESENT'"),
    ]),
    "lms_activity": ("lms_activity_id", []),
    "library_transactions": ("library_transaction_id", [
        ("is_overdue", "COALESCE(overdue_days, 0) > 0"),
    ]),
    "inventory_movements": ("movement_id", []),
    "placement_applications": ("placement_id", [
        ("is_placed", "placement_status IN ('OFFERED', 'ACCEPTED')"),
    ]),
    "hostel_allocations": ("hostel_allocation_id", [
        ("is_occupied", "occupancy_status = 'OCCUPIED'"),
    ]),
    "transport_allocations": ("transport_allocation_id", []),
}


def build_model(dataset: str, columns: list[tuple[str, str]]) -> str:
    key, extras = DERIVED.get(dataset, (columns[0][0], []))
    names = [c for c, _ in columns]
    select_lines = [f"    {name}" for name in names]
    select_lines += [f"    {expr} as {alias}" for alias, expr in extras]
    select_lines.append("    _load_batch_id")
    select_lines.append("    _loaded_at")
    select_block = ",\n".join(select_lines)

    return f"""-- Staging: {dataset}
-- Typed, deduplicated, one row per business key. No business logic beyond
-- obvious derivations; everything else belongs in the core layer.
with source as (

    select * from {{{{ source('raw', '{dataset}') }}}}

),

deduplicated as (

    select *
    from source
    qualify row_number() over (
        partition by {key}
        order by _loaded_at desc
    ) = 1

)

select
{select_block}
from deduplicated
"""


def build_sources_yml() -> str:
    lines = [
        "version: 2",
        "",
        "sources:",
        "  - name: raw",
        "    description: >",
        "      Landing tables loaded 1:1 from the CSV extracts by",
        "      python/ingestion/loader.py. No business rules applied.",
        '    database: "{{ env_var(\'SNOWFLAKE_DATABASE\', \'EDUCATION_DW_DEV\') }}"',
        "    schema: RAW",
        "    loader: python.ingestion.loader",
        "    loaded_at_field: _loaded_at",
        "    freshness:",
        "      warn_after: {count: 24, period: hour}",
        "      error_after: {count: 72, period: hour}",
        "    tables:",
    ]
    for dataset, (domain, columns) in SCHEMA.items():
        key = DERIVED.get(dataset, (columns[0][0], []))[0]
        lines += [
            f"      - name: {dataset}",
            f"        description: \"RAW.{dataset.upper()} — source domain: {domain}\"",
            "        columns:",
            f"          - name: {key}",
            "            tests: [not_null]",
        ]
    return "\n".join(lines) + "\n"


def main() -> int:
    OUT.mkdir(parents=True, exist_ok=True)
    for dataset, (_domain, columns) in SCHEMA.items():
        (OUT / f"stg_{dataset}.sql").write_text(
            build_model(dataset, columns), encoding="utf-8")
    (OUT / "_sources.yml").write_text(build_sources_yml(), encoding="utf-8")
    print(f"generated {len(SCHEMA)} staging models in {OUT}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
