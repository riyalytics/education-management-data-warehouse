-- Staging: library_transactions
-- Typed, deduplicated, one row per business key. No business logic beyond
-- obvious derivations; everything else belongs in the core layer.
with source as (

    select * from {{ source('raw', 'library_transactions') }}

),

deduplicated as (

    select *
    from source
    qualify row_number() over (
        partition by library_transaction_id
        order by _loaded_at desc
    ) = 1

)

select
    library_transaction_id,
    book_id,
    student_id,
    campus_id,
    issue_date,
    due_date,
    return_date,
    is_returned,
    overdue_days,
    fine_amount,
    COALESCE(overdue_days, 0) > 0 as is_overdue,
    _load_batch_id,
    _loaded_at
from deduplicated
