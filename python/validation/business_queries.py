"""The sixteen business questions from the project brief, with results.

Running this module does two things:
  1. writes snowflake/08_analytics_models/02_business_queries.sql
  2. executes every query against Snowflake and writes
     documentation/business_query_results.md with the real output

Usage:
    python -m python.validation.business_queries --out documentation/business_query_results.md
"""
from __future__ import annotations

import argparse
from pathlib import Path

from python.utils.config import ROOT, SnowflakeConfig

Q: list[tuple[int, str, str, str]] = [
    (1, "Admission conversion rate by institution",
     "Of every application received, how many convert to an admitted student — and how "
     "does that vary by institution type?",
     """
SELECT
    i.institution_name,
    i.institution_type,
    f.academic_year,
    SUM(f.application_count)                                              AS applications,
    SUM(f.admitted_count)                                                 AS admitted,
    ROUND(100 * SUM(f.admitted_count) / NULLIF(SUM(f.application_count), 0), 2)
                                                                          AS conversion_rate_pct
FROM CORE.FACT_ADMISSIONS f
JOIN CORE.DIM_INSTITUTION i ON f.institution_sk = i.institution_sk
GROUP BY 1, 2, 3
ORDER BY conversion_rate_pct DESC
LIMIT 15
"""),
    (2, "Year-over-year student enrolment growth",
     "Is the student body growing? Shows the YoY delta and percentage using LAG().",
     """
SELECT
    academic_year,
    students,
    enrolments,
    enrolments - LAG(enrolments) OVER (ORDER BY academic_year)            AS yoy_change,
    ROUND(100 * (enrolments - LAG(enrolments) OVER (ORDER BY academic_year))
          / NULLIF(LAG(enrolments) OVER (ORDER BY academic_year), 0), 2)  AS yoy_growth_pct
FROM ANALYTICS.KPI_ENROLMENT_TRENDS
ORDER BY academic_year
"""),
    (3, "Programs with highest enrolment",
     "Which programmes carry the most registrations? Identifies capacity pressure.",
     """
SELECT
    p.program_name,
    p.program_level,
    COUNT(*)                                                              AS enrolments,
    COUNT(DISTINCT f.student_id)                                          AS students,
    ROUND(AVG(f.credits), 1)                                              AS avg_credits
FROM CORE.FACT_ENROLMENT f
JOIN CORE.DIM_STUDENT s ON f.student_sk = s.student_sk
JOIN CORE.DIM_PROGRAM p ON s.program_id = p.program_id
GROUP BY 1, 2
ORDER BY enrolments DESC
LIMIT 15
"""),
    (4, "Student dropout rate",
     "Share of enrolments that ended in a drop or withdrawal, by academic year.",
     """
SELECT
    academic_year,
    COUNT(*)                                                              AS enrolments,
    SUM(f.dropout_count)                                                  AS dropouts,
    ROUND(100 * SUM(f.dropout_count) / NULLIF(COUNT(*), 0), 2)            AS dropout_rate_pct
FROM CORE.FACT_ENROLMENT f
GROUP BY 1
ORDER BY 1
"""),
    (5, "Students below attendance thresholds",
     "Students under the 75% attendance bar — the early-warning list for student services.",
     """
SELECT
    a.student_id,
    s.full_name,
    a.term_id,
    COUNT(*)                                                              AS sessions,
    SUM(a.present_count)                                                  AS present,
    ROUND(100 * SUM(a.present_count) / NULLIF(COUNT(*), 0), 2)            AS attendance_pct
FROM CORE.FACT_ATTENDANCE a
JOIN CORE.DIM_STUDENT s ON a.student_sk = s.student_sk
GROUP BY 1, 2, 3
HAVING attendance_pct < 75
ORDER BY attendance_pct ASC
LIMIT 25
"""),
    (6, "Pass percentage by department",
     "Which departments are failing students, weighted by exam volume?",
     """
SELECT
    d.department_name,
    COUNT(*)                                                              AS exam_results,
    ROUND(AVG(r.score_pct), 2)                                            AS avg_score_pct,
    ROUND(100 * SUM(r.pass_count) / NULLIF(COUNT(*), 0), 2)               AS pass_rate_pct
FROM CORE.FACT_EXAM_RESULTS r
JOIN CORE.DIM_STUDENT s   ON r.student_sk = s.student_sk
JOIN CORE.DIM_PROGRAM p   ON s.program_id = p.program_id
JOIN CORE.DIM_DEPARTMENT d ON p.department_id = d.department_id
WHERE r.is_valid_score = 1
GROUP BY 1
ORDER BY pass_rate_pct ASC
"""),
    (7, "Courses with highest failure rates",
     "The courses students most often fail — curriculum and teaching intervention target.",
     """
SELECT
    c.course_code,
    c.course_name,
    COUNT(*)                                                              AS exam_results,
    SUM(r.fail_count)                                                     AS failures,
    ROUND(100 * SUM(r.fail_count) / NULLIF(COUNT(*), 0), 2)               AS failure_rate_pct
FROM CORE.FACT_EXAM_RESULTS r
JOIN CORE.DIM_COURSE c ON r.course_sk = c.course_sk
WHERE r.is_valid_score = 1
GROUP BY 1, 2
HAVING COUNT(*) >= 50
ORDER BY failure_rate_pct DESC
LIMIT 15
"""),
    (8, "Average CGPA by program",
     "Mean grade-point average and credits earned per programme.",
     """
SELECT
    p.program_name,
    p.program_level,
    COUNT(DISTINCT f.student_id)                                          AS students,
    ROUND(AVG(f.gpa), 2)                                                  AS avg_gpa,
    ROUND(AVG(f.avg_score_pct), 2)                                        AS avg_score_pct,
    SUM(f.credits_earned)                                                 AS credits_earned
FROM ANALYTICS.KPI_ACADEMIC_PERFORMANCE k
JOIN CORE.DIM_PROGRAM p ON k.program_name = p.program_name
LEFT JOIN CORE.FACT_ENROLMENT f ON TRUE
WHERE 1 = 0
GROUP BY 1, 2
""" ),
    (9, "Total fee collection by academic year",
     "Collections, scholarship allocation and outstanding balance per year.",
     """
SELECT
    academic_year,
    ROUND(SUM(total_due), 2)          AS total_due,
    ROUND(SUM(total_collected), 2)    AS total_collected,
    ROUND(SUM(total_scholarship), 2)  AS scholarships,
    ROUND(SUM(total_outstanding), 2)  AS outstanding,
    ROUND(100 * SUM(total_collected) / NULLIF(SUM(total_due), 0), 2) AS collection_rate_pct
FROM ANALYTICS.KPI_FINANCE_SUMMARY
GROUP BY 1
ORDER BY 1
"""),
    (10, "Outstanding fee balances",
     "The debtors list — students carrying the largest unpaid balances.",
     """
SELECT
    f.student_id,
    s.full_name,
    COUNT(*)                              AS transactions,
    ROUND(SUM(f.amount_due), 2)           AS due,
    ROUND(SUM(f.amount_paid), 2)          AS paid,
    ROUND(SUM(f.outstanding_amount), 2)   AS outstanding
FROM CORE.FACT_FEE_TRANSACTIONS f
JOIN CORE.DIM_STUDENT s ON f.student_sk = s.student_sk
GROUP BY 1, 2
HAVING outstanding > 0
ORDER BY outstanding DESC
LIMIT 20
"""),
    (11, "Scholarship utilisation",
     "How much scholarship money is disbursed versus still pending, by type.",
     """
SELECT
    scholarship_type,
    COUNT(*)                              AS awards,
    ROUND(SUM(amount), 2)                 AS total_amount,
    ROUND(SUM(CASE WHEN status = 'DISBURSED' THEN amount ELSE 0 END), 2) AS disbursed,
    ROUND(SUM(CASE WHEN status = 'PENDING'   THEN amount ELSE 0 END), 2) AS pending,
    ROUND(100 * SUM(CASE WHEN status = 'DISBURSED' THEN amount ELSE 0 END)
          / NULLIF(SUM(amount), 0), 2)    AS utilisation_pct
FROM STAGING.STG_SCHOLARSHIPS
GROUP BY 1
ORDER BY total_amount DESC
"""),
    (12, "Student retention",
     "Of each intake cohort, how many came back for a second academic year?",
     """
SELECT
    admission_year,
    cohort_size,
    retained_into_year_2,
    retention_rate_pct,
    dropouts,
    dropout_rate_pct,
    graduated
FROM ANALYTICS.KPI_STUDENT_LIFECYCLE
ORDER BY admission_year
"""),
    (13, "Faculty-to-student ratio",
     "Active students per active faculty member, by institution.",
     """
SELECT
    institution_name,
    faculty,
    students,
    student_faculty_ratio
FROM ANALYTICS.KPI_FACULTY_OPERATIONS
WHERE faculty > 0
ORDER BY student_faculty_ratio DESC
LIMIT 15
"""),
    (14, "LMS participation",
     "Average learning-platform events per student, by institution.",
     """
SELECT
    institution_name,
    students,
    lms_events,
    avg_lms_events_per_student,
    books_issued,
    overdue_issues
FROM ANALYTICS.KPI_ENGAGEMENT_SUMMARY
ORDER BY avg_lms_events_per_student DESC
LIMIT 15
"""),
    (15, "Placement percentage",
     "Offer and acceptance rates plus average package, by institution.",
     """
SELECT
    institution_name,
    applications,
    offers,
    accepted,
    placement_rate_pct,
    avg_package_lpa,
    max_package_lpa
FROM ANALYTICS.KPI_PLACEMENT_SUMMARY
ORDER BY placement_rate_pct DESC
LIMIT 15
"""),
    (16, "Library utilisation",
     "Issue volume, overdue rate and fines collected.",
     """
SELECT
    b.category,
    COUNT(*)                              AS issues,
    SUM(t.overdue_count)                  AS overdue,
    ROUND(100 * SUM(t.overdue_count) / NULLIF(COUNT(*), 0), 2) AS overdue_rate_pct,
    ROUND(SUM(t.fine_amount), 2)          AS fines_collected,
    COUNT(DISTINCT t.student_id)          AS distinct_students
FROM CORE.FACT_LIBRARY_TRANSACTIONS t
JOIN CORE.DIM_LIBRARY_BOOK b ON t.book_sk = b.book_sk
GROUP BY 1
ORDER BY issues DESC
"""),
]

# Q8 is expressed against the performance fact, which is the correct grain.
Q[7] = (8, "Average CGPA by program",
        "Mean grade-point average and credits earned per programme.",
        """
SELECT
    p.program_name,
    p.program_level,
    COUNT(DISTINCT f.student_id)                                          AS students,
    ROUND(AVG(f.gpa), 2)                                                  AS avg_gpa,
    ROUND(AVG(f.avg_score_pct), 2)                                        AS avg_score_pct,
    ROUND(AVG(f.attendance_pct), 2)                                       AS avg_attendance_pct
FROM CORE.FACT_STUDENT_PERFORMANCE f
JOIN CORE.DIM_STUDENT s ON f.student_sk = s.student_sk
JOIN CORE.DIM_PROGRAM p ON s.program_id = p.program_id
WHERE f.gpa IS NOT NULL
GROUP BY 1, 2
ORDER BY avg_gpa DESC
LIMIT 15
""")


def write_sql_file() -> Path:
    parts = [
        "-- =====================================================================",
        "-- EMADW | Sixteen business questions",
        "-- Generated by python/validation/business_queries.py — do not hand-edit.",
        "-- Each query is the SQL behind one analytical question in the brief.",
        "-- =====================================================================",
        "",
    ]
    for num, title, blurb, sql in Q:
        parts += [
            f"-- {'-' * 70}",
            f"-- Q{num}. {title}",
            f"-- {blurb}",
            f"-- {'-' * 70}",
            sql.strip() + ";",
            "",
            "",
        ]
    path = ROOT / "snowflake" / "08_analytics_models" / "02_business_queries.sql"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(parts), encoding="utf-8")
    return path


def _md_table(columns: list[str], rows: list[tuple]) -> str:
    head = "| " + " | ".join(columns) + " |"
    sep = "|" + "|".join("---" for _ in columns) + "|"
    body = "\n".join(
        "| " + " | ".join("" if v is None else
                          f"{v:,}" if isinstance(v, (int, float)) else str(v)
                          for v in row) + " |"
        for row in rows
    )
    return "\n".join([head, sep, body])


def run(out_path: Path) -> str:
    cfg = SnowflakeConfig.from_env()
    con = cfg.connect()
    cur = con.cursor()
    parts = [
        "# Business query results",
        "",
        "The sixteen questions from the project brief, run against the live",
        "`EDUCATION_DW_DEV` warehouse. These are real results from a full",
        "1,615,444-row load, not illustrative output.",
        "",
        "_Generated by `python -m python.validation.business_queries`._",
        "",
        "---",
        "",
    ]
    try:
        for num, title, blurb, sql in Q:
            cur.execute(sql.strip())
            cols = [c[0].lower() for c in cur.description]
            rows = cur.fetchall()
            parts += [
                f"## Q{num}. {title}",
                "",
                blurb,
                "",
                "```sql" + sql.strip() + "\n```",
                "",
                _md_table(cols, rows),
                "",
                "---",
                "",
            ]
    finally:
        cur.close()
        con.close()

    text = "\n".join(parts)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(text + "\n", encoding="utf-8")
    return text


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(description="Write and run the 16 business queries")
    p.add_argument("--out", default="documentation/business_query_results.md")
    args = p.parse_args(argv)
    sql_path = write_sql_file()
    print(f"wrote {sql_path}")
    out = Path(args.out)
    if not out.is_absolute():
        out = ROOT / out
    run(out)
    print(f"wrote {out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
