-- Fact: one row per exam result. Grain = exam_result_id.
with r as (select * from {{ ref('stg_exam_results') }}),
stu as (select student_id, student_sk from {{ ref('int_student_current') }}),
course as (select course_id, course_sk from {{ ref('dim_course') }}),
dates as (select date_sk, date_day from {{ ref('dim_date') }})

select
    r.exam_result_id,
    stu.student_sk,
    r.student_id,
    c.course_sk,
    r.term_id,
    d.date_sk                       as exam_date_sk,
    r.exam_type,
    r.marks_obtained,
    r.max_marks,
    r.score_pct,
    r.grade,
    r.grade_points,
    r.result_status,
    1                               as exam_count,
    iff(r.is_pass, 1, 0)            as pass_count,
    iff(r.is_pass, 0, 1)            as fail_count,
    -- scores outside 0-100 are impossible; flag them rather than drop the row
    iff(r.score_pct between 0 and 100, 1, 0) as is_valid_score
from r
left join stu    on r.student_id = stu.student_id
left join course c on r.course_id = c.course_id
left join dates d  on r.exam_date = d.date_day
