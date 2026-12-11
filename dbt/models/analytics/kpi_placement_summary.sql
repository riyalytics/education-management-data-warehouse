-- KPI: placement rate and average package by institution.
with p as (select * from {{ ref('fact_placements') }}),
inst as (select institution_sk, institution_name from {{ ref('dim_institution') }})

select
    inst.institution_name,
    count(*)                                        as applications,
    sum(p.offer_count)                              as offers,
    sum(p.accepted_count)                           as accepted,
    round(100 * sum(p.offer_count) / nullif(count(*), 0), 2) as placement_rate_pct,
    round(avg(nullif(p.package_lpa, 0)), 2)         as avg_package_lpa,
    round(max(p.package_lpa), 2)                    as max_package_lpa,
    round(median(nullif(p.package_lpa, 0)), 2)      as median_package_lpa
from p
left join inst on p.institution_sk = inst.institution_sk
group by 1
