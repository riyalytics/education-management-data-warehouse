-- Fact: one row per faculty attendance record. Grain = faculty_attendance_id.
with a as (select * from {{ ref('stg_faculty_attendance') }}),
fac as (select faculty_id, faculty_sk from {{ ref('dim_faculty') }}),
dates as (select date_sk, date_day from {{ ref('dim_date') }})

select
    a.faculty_attendance_id,
    fac.faculty_sk,
    a.employee_id,
    d.date_sk                       as attendance_date_sk,
    a.attendance_status,
    a.classes_taken,
    1                               as attendance_days,
    iff(a.is_present, 1, 0)         as present_days
from a
left join fac on a.employee_id = fac.faculty_id
left join dates d on a.attendance_date = d.date_day
