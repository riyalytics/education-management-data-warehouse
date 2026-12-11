-- Power BI source: Dashboard 3 — Academic Performance.
select
    p.institution_name,
    p.department_name,
    p.program_name,
    p.exam_results,
    p.avg_score_pct,
    p.pass_rate_pct,
    p.failures,
    (select round(avg(attendance_pct), 2)
       from {{ ref('fact_student_performance') }}) as overall_attendance_pct
from {{ ref('kpi_academic_performance') }} p
