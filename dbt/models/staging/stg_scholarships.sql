-- Staging: scholarships
-- Typed, deduplicated, one row per business key. No business logic beyond
-- obvious derivations; everything else belongs in the core layer.
with source as (

    select * from {{ source('raw', 'scholarships') }}

),

deduplicated as (

    select *
    from source
    qualify row_number() over (
        partition by scholarship_id
        order by _loaded_at desc
    ) = 1

)

select
    scholarship_id,
    student_id,
    institution_id,
    scholarship_type,
    amount,
    academic_year,
    status,
    _load_batch_id,
    _loaded_at
from deduplicated
