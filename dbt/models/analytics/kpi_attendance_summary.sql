-- KPI: attendance rate by institution and term, plus students below threshold.
with a as (select * from {{ ref('fact_attendance') }}),
stu as (select student_sk, institution_id from {{ ref('dim_student') }}),
inst as (select institution_id, institution_name from {{ ref('dim_institution') }}),
threshold as (select {{ var("attendance_threshold_pct") }} as pct)

select
    inst.institution_name,
    a.term_id,
    count(distinct a.student_id)                            as students,
    sum(a.session_count)                                    as sessions,
    sum(a.present_count)                                    as present,
    round(100 * sum(a.present_count) / nullif(sum(a.session_count), 0), 2) as attendance_rate_pct,
    sum(a.unknown_status_count)                             as unknown_status_rows,
    sum(case when stu_student_rate.rate < (select pct from threshold) then 1 else 0 end)
                                                            as students_below_threshold
from a
left join stu  on a.student_sk = stu.student_sk
left join inst on stu.institution_id = inst.institution_id
left join (
    select student_id, term_id,
           100.0 * sum(present_count) / nullif(sum(session_count), 0) as rate
    from {{ ref('fact_attendance') }}
    group by 1, 2
) stu_student_rate
    on a.student_id = stu_student_rate.student_id and a.term_id = stu_student_rate.term_id
group by 1, 2
