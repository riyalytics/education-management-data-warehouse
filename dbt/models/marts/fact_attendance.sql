-- Fact: one row per attendance event. Grain = attendance_id.
-- Highest-volume fact in the warehouse.
with a as (select * from {{ ref('stg_student_attendance') }}),
stu as (select student_id, student_sk from {{ ref('int_student_current') }}),
cls as (select class_id, class_sk from {{ ref('dim_class') }}),
dates as (select date_sk, date_day from {{ ref('dim_date') }})

select
    a.attendance_id,
    stu.student_sk,
    a.student_id,
    cls.class_sk,
    a.term_id,
    d.date_sk                       as session_date_sk,
    a.attendance_status,
    a.session_number,
    1                               as session_count,
    iff(a.is_present, 1, 0)         as present_count,
    iff(a.attendance_status = 'ABSENT', 1, 0) as absent_count,
    iff(a.attendance_status IS NULL, 1, 0)    as unknown_status_count
from a
left join stu   on a.student_id = stu.student_id
left join cls   on a.class_id = cls.class_id
left join dates d on a.session_date = d.date_day
