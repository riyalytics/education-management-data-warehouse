-- KPI: retention and dropout by admission cohort.
with s as (
    select student_id, admission_year, student_status
    from {{ ref('int_student_current') }}
),
enrol as (
    select student_id, count(distinct term_id) as terms_enrolled,
           count(distinct academic_year) as years_enrolled
    from {{ ref('fact_enrolment') }}
    group by 1
)
select
    s.admission_year,
    count(*)                                                as cohort_size,
    sum(iff(coalesce(e.years_enrolled, 0) >= 2, 1, 0))      as retained_into_year_2,
    round(100 * sum(iff(coalesce(e.years_enrolled, 0) >= 2, 1, 0))
          / nullif(count(*), 0), 2)                         as retention_rate_pct,
    sum(iff(s.student_status = 'DROPOUT', 1, 0))            as dropouts,
    round(100 * sum(iff(s.student_status = 'DROPOUT', 1, 0))
          / nullif(count(*), 0), 2)                         as dropout_rate_pct,
    sum(iff(s.student_status = 'GRADUATED', 1, 0))          as graduated
from s
left join enrol e on s.student_id = e.student_id
group by 1
