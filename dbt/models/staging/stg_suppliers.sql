-- Staging: suppliers
-- Typed, deduplicated, one row per business key. No business logic beyond
-- obvious derivations; everything else belongs in the core layer.
with source as (

    select * from {{ source('raw', 'suppliers') }}

),

deduplicated as (

    select *
    from source
    qualify row_number() over (
        partition by supplier_id
        order by _loaded_at desc
    ) = 1

)

select
    supplier_id,
    supplier_name,
    category,
    city,
    state,
    status,
    _load_batch_id,
    _loaded_at
from deduplicated
