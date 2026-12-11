-- KPI: LMS participation and library utilisation per student cohort.
with lms as (
    select student_sk,
           count(*) as activities,
           sum(activity_count) as total_events,
           sum(completed_count) as completed,
           round(avg(duration_minutes), 1) as avg_duration_min
    from {{ ref('fact_lms_activity') }}
    group by 1
),
lib as (
    select student_sk,
           count(*) as issues,
           sum(overdue_count) as overdue,
           sum(fine_amount) as fines
    from {{ ref('fact_library_transactions') }}
    group by 1
),
stu as (select student_sk, institution_id from {{ ref('dim_student') }}),
inst as (select institution_id, institution_name from {{ ref('dim_institution') }})
select
    inst.institution_name,
    count(distinct stu.student_sk)                      as students,
    coalesce(sum(lms.activities), 0)                    as lms_events,
    round(avg(coalesce(lms.activities, 0)), 1)          as avg_lms_events_per_student,
    coalesce(sum(lib.issues), 0)                        as books_issued,
    coalesce(sum(lib.overdue), 0)                       as overdue_issues,
    round(coalesce(sum(lib.fines), 0), 2)               as library_fines
from stu
left join lms on stu.student_sk = lms.student_sk
left join lib on stu.student_sk = lib.student_sk
left join inst on stu.institution_id = inst.institution_id
group by 1
