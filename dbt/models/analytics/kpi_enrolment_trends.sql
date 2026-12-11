-- KPI: enrolment volume and year-over-year growth.
with f as (
    select academic_year, enrolment_count, active_enrolment_count,
           earned_credits, student_id, dropout_count
    from {{ ref('fact_enrolment') }}
),
agg as (
    select
        academic_year,
        count(distinct student_id)      as students,
        sum(enrolment_count)            as enrolments,
        sum(active_enrolment_count)     as active_enrolments,
        sum(earned_credits)             as credits_earned,
        sum(dropout_count)              as dropouts
    from f
    group by 1
)
select
    academic_year,
    students,
    enrolments,
    active_enrolments,
    credits_earned,
    dropouts,
    round(100 * dropouts / nullif(enrolments, 0), 2) as dropout_rate_pct,
    enrolments - lag(enrolments) over (order by academic_year) as yoy_enrolment_change,
    round(100 * (enrolments - lag(enrolments) over (order by academic_year))
          / nullif(lag(enrolments) over (order by academic_year), 0), 2) as yoy_growth_pct
from agg
order by academic_year
