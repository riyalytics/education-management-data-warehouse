-- Fact: one row per admission application. Grain = application_id.
with a as (select * from {{ ref('stg_applications') }}),
inst as (select institution_id, institution_sk from {{ ref('dim_institution') }}),
prog as (select program_id, program_sk from {{ ref('dim_program') }}),
camp as (select campaign_id, md5(campaign_id) as campaign_sk from {{ ref('stg_campaigns') }}),
dates as (select date_sk, date_day from {{ ref('dim_date') }})

select
    a.application_id,
    inst.institution_sk,
    prog.program_sk,
    camp.campaign_sk,
    d_applied.date_sk                              as applied_date_sk,
    d_admit.date_sk                                as admission_date_sk,
    a.application_source,
    a.academic_year,
    a.application_status,
    a.entrance_score,
    a.eligibility_verified,
    1                                              as application_count,
    iff(a.is_admitted, 1, 0)                       as admitted_count,
    iff(a.application_status = 'REJECTED', 1, 0)   as rejected_count
from a
left join inst on a.institution_id = inst.institution_id
left join prog on a.program_id = prog.program_id
left join camp on a.campaign_id = camp.campaign_id
left join dates d_applied on a.applied_date = d_applied.date_day
left join dates d_admit on a.admission_date = d_admit.date_day
