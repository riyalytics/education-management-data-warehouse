-- KPI: faculty strength, teaching load and student-to-faculty ratio.
with fac as (
    select institution_id, count(*) as faculty_count
    from {{ ref('dim_faculty') }}
    where is_active
    group by 1
),
stu as (
    select institution_id, count(*) as student_count
    from {{ ref('int_student_current') }}
    where student_status = 'ACTIVE'
    group by 1
),
load as (
    select cl.faculty_employee_id, count(distinct cl.class_id) as sections
    from {{ ref('dim_class') }} cl
    group by 1
),
att as (
    select employee_id, avg(present_days) as avg_present_days
    from {{ ref('fact_faculty_attendance') }}
    group by 1
)
select
    i.institution_name,
    coalesce(f.faculty_count, 0)                                as faculty,
    coalesce(s.student_count, 0)                                as students,
    round(coalesce(s.student_count, 0) / nullif(f.faculty_count, 0), 2) as student_faculty_ratio,
    coalesce(f.faculty_count, 0)                                as active_faculty
from {{ ref('dim_institution') }} i
left join fac f on i.institution_id = f.institution_id
left join stu s on i.institution_id = s.institution_id
