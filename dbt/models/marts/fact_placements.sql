-- Fact: one row per placement application. Grain = placement_id.
with p as (select * from {{ ref('stg_placement_applications') }}),
stu as (select student_id, student_sk from {{ ref('int_student_current') }}),
prog as (select program_id, program_sk from {{ ref('dim_program') }}),
inst as (select institution_id, institution_sk from {{ ref('dim_institution') }}),
dates as (select date_sk, date_day from {{ ref('dim_date') }})

select
    p.placement_id,
    stu.student_sk,
    inst.institution_sk,
    prog.program_sk,
    p.student_id,
    p.company_id,
    p.company_name,
    p.industry,
    p.job_role,
    d.date_sk                       as application_date_sk,
    p.placement_status,
    p.package_lpa,
    1                               as application_count,
    iff(p.is_placed, 1, 0)          as offer_count,
    iff(p.placement_status = 'ACCEPTED', 1, 0) as accepted_count,
    iff(p.is_placed, p.package_lpa, 0)        as placed_package_lpa
from p
left join stu  on p.student_id = stu.student_id
left join prog on p.program_id = prog.program_id
left join inst on p.institution_id = inst.institution_id
left join dates d on p.application_date = d.date_day
