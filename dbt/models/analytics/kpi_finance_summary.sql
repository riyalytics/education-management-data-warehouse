-- KPI: fee collection, outstanding balances and scholarship utilisation.
with f as (select * from {{ ref('fact_fee_transactions') }}),
inst as (select institution_sk, institution_name from {{ ref('dim_institution') }})

select
    inst.institution_name,
    f.academic_year,
    sum(f.amount_due)                               as total_due,
    sum(f.amount_paid)                              as total_collected,
    sum(f.scholarship_amount)                       as total_scholarship,
    sum(f.outstanding_amount)                       as total_outstanding,
    round(100 * sum(f.amount_paid) / nullif(sum(f.amount_due), 0), 2) as collection_rate_pct,
    sum(f.negative_amount_flag)                     as negative_amount_anomalies,
    sum(f.overpayment_flag)                         as overpayment_anomalies,
    sum(f.transaction_count)                        as transactions
from f
left join inst on f.institution_sk = inst.institution_sk
group by 1, 2
