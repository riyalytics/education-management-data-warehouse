-- KPI: admission conversion by institution and academic year.
with f as (select * from {{ ref('fact_admissions') }}),
inst as (select institution_sk, institution_name, institution_type from {{ ref('dim_institution') }})

select
    inst.institution_name,
    inst.institution_type,
    f.academic_year,
    sum(f.application_count)                        as applications,
    sum(iff(f.application_status = 'ENQUIRY', 1, 0))     as enquiries,
    sum(iff(f.application_status = 'APPLIED', 1, 0))     as applied,
    sum(iff(f.application_status = 'SHORTLISTED', 1, 0)) as shortlisted,
    sum(iff(f.application_status = 'INTERVIEWED', 1, 0)) as interviewed,
    sum(iff(f.application_status = 'OFFERED', 1, 0))     as offered,
    sum(f.admitted_count)                           as admitted,
    sum(f.rejected_count)                           as rejected,
    round(100 * sum(f.admitted_count) / nullif(sum(f.application_count), 0), 2) as conversion_rate_pct
from f
left join inst on f.institution_sk = inst.institution_sk
group by 1, 2, 3
