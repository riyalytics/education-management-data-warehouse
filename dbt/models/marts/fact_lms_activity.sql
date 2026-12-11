-- Fact: one row per LMS activity event. Grain = lms_activity_id.
with l as (select * from {{ ref('stg_lms_activity') }}),
stu as (select student_id, student_sk from {{ ref('int_student_current') }}),
course as (select course_id, course_sk from {{ ref('dim_course') }}),
dates as (select date_sk, date_day from {{ ref('dim_date') }})

select
    l.lms_activity_id,
    stu.student_sk,
    c.course_sk,
    l.student_id,
    l.term_id,
    d.date_sk                       as activity_date_sk,
    l.activity_type,
    l.duration_minutes,
    l.completion_flag,
    l.score,
    1                               as activity_count,
    iff(l.completion_flag, 1, 0)    as completed_count,
    case when l.completion_flag then l.duration_minutes else 0 end as completed_minutes
from l
left join stu    on l.student_id = stu.student_id
left join course c on l.course_id = c.course_id
left join dates d  on l.activity_date = d.date_day
