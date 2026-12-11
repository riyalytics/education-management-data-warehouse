-- Staging: institutions
-- Typed, deduplicated, one row per business key. No business logic beyond
-- obvious derivations; everything else belongs in the core layer.
with source as (

    select * from {{ source('raw', 'institutions') }}

),

deduplicated as (

    select *
    from source
    qualify row_number() over (
        partition by institution_id
        order by _loaded_at desc
    ) = 1

)

select
    institution_id,
    institution_name,
    institution_type,
    state,
    city,
    established_year,
    affiliation,
    is_active,
    _load_batch_id,
    _loaded_at
from deduplicated
