-- Staging: fee_transactions
-- Typed, deduplicated, one row per business key. No business logic beyond
-- obvious derivations; everything else belongs in the core layer.
with source as (

    select * from {{ source('raw', 'fee_transactions') }}

),

deduplicated as (

    select *
    from source
    qualify row_number() over (
        partition by fee_transaction_id
        order by _loaded_at desc
    ) = 1

)

select
    fee_transaction_id,
    student_id,
    institution_id,
    term_id,
    academic_year,
    fee_type,
    amount_due,
    amount_paid,
    scholarship_amount,
    outstanding_amount,
    payment_mode,
    transaction_date,
    payment_status,
    receipt_number,
    payment_status = 'PAID' as is_paid,
    ROUND(amount_paid / NULLIF(amount_due, 0) * 100, 2) as collection_pct,
    _load_batch_id,
    _loaded_at
from deduplicated
