-- Fact: one row per fee transaction. Grain = fee_transaction_id.
with f as (select * from {{ ref('stg_fee_transactions') }}),
stu as (select student_id, student_sk from {{ ref('int_student_current') }}),
inst as (select institution_id, institution_sk from {{ ref('dim_institution') }}),
ft as (select fee_type, fee_type_sk from {{ ref('dim_fee_type') }}),
pm as (select payment_mode, payment_method_sk from {{ ref('dim_payment_method') }}),
dates as (select date_sk, date_day from {{ ref('dim_date') }})

select
    f.fee_transaction_id,
    stu.student_sk,
    inst.institution_sk,
    ft.fee_type_sk,
    pm.payment_method_sk,
    f.student_id,
    f.term_id,
    d.date_sk                       as transaction_date_sk,
    f.academic_year,
    f.fee_type,
    f.payment_mode,
    f.payment_status,
    f.amount_due,
    f.amount_paid,
    f.scholarship_amount,
    f.outstanding_amount,
    1                               as transaction_count,
    iff(f.is_paid, 1, 0)            as paid_count,
    -- Data quality flags surfaced as measures so they are monitorable.
    iff(f.amount_paid < 0, 1, 0)    as negative_amount_flag,
    iff(f.amount_due > 0 and f.amount_paid > f.amount_due, 1, 0) as overpayment_flag
from f
left join stu  on f.student_id = stu.student_id
left join inst on f.institution_id = inst.institution_id
left join ft   on f.fee_type = ft.fee_type
left join pm   on f.payment_mode = pm.payment_mode
left join dates d on f.transaction_date = d.date_day
