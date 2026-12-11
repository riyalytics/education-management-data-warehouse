-- KPI: pass percentage and average score by institution, department and program.
with x as (select * from {{ ref('fact_exam_results') }}),
stu as (select student_sk, program_id, institution_id from {{ ref('dim_student') }}),
prog as (select program_sk, program_name, department_id from {{ ref('dim_program') }}),
dept as (select department_id, department_name from {{ ref('dim_department') }}),
inst as (select institution_id, institution_name from {{ ref('dim_institution') }})

select
    inst.institution_name,
    dept.department_name,
    prog.program_name,
    count(*)                                        as exam_results,
    round(avg(x.score_pct), 2)                      as avg_score_pct,
    round(100 * sum(x.pass_count) / nullif(count(*), 0), 2) as pass_rate_pct,
    sum(x.fail_count)                               as failures,
    sum(1 - x.is_valid_score)                       as invalid_scores
from x
left join stu  on x.student_sk = stu.student_sk
left join prog on stu.program_id = prog.program_sk
left join dept on prog.department_id = dept.department_id
left join inst on stu.institution_id = inst.institution_id
group by 1, 2, 3
