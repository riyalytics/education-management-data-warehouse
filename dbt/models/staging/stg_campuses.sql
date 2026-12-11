-- Staging: campuses
-- Typed, deduplicated, one row per business key. No business logic beyond
-- obvious derivations; everything else belongs in the core layer.
with source as (

    select * from {{ source('raw', 'campuses') }}

),

deduplicated as (

    select *
    from source
    qualify row_number() over (
        partition by campus_id
        order by _loaded_at desc
    ) = 1

)

select
    campus_id,
    institution_id,
    campus_name,
    address,
    city,
    state,
    capacity,
    _load_batch_id,
    _loaded_at
from deduplicated
