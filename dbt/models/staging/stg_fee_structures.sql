-- Staging: fee_structures
-- Typed, deduplicated, one row per business key. No business logic beyond
-- obvious derivations; everything else belongs in the core layer.
with source as (

    select * from {{ source('raw', 'fee_structures') }}

),

deduplicated as (

    select *
    from source
    qualify row_number() over (
        partition by fee_structure_id
        order by _loaded_at desc
    ) = 1

)

select
    fee_structure_id,
    program_id,
    institution_id,
    fee_type,
    amount,
    frequency,
    _load_batch_id,
    _loaded_at
from deduplicated
