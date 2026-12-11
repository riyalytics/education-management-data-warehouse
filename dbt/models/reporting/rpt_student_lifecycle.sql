-- Power BI source: Dashboard 2 — Student Lifecycle (funnel + retention).
select
    l.admission_year,
    l.cohort_size,
    l.retention_rate_pct,
    l.dropout_rate_pct,
    l.graduated,
    (select sum(applications) from {{ ref('kpi_admission_funnel') }} a
      where a.academic_year = l.admission_year) as applications,
    (select sum(admitted) from {{ ref('kpi_admission_funnel') }} a
      where a.academic_year = l.admission_year) as admitted,
    (select sum(enrolments) from {{ ref('kpi_enrolment_trends') }} e
      where e.academic_year = l.admission_year) as enrolments
from {{ ref('kpi_student_lifecycle') }} l
