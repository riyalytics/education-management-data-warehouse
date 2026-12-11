-- Staging: inventory_items
-- Typed, deduplicated, one row per business key. No business logic beyond
-- obvious derivations; everything else belongs in the core layer.
with source as (

    select * from {{ source('raw', 'inventory_items') }}

),

deduplicated as (

    select *
    from source
    qualify row_number() over (
        partition by item_id
        order by _loaded_at desc
    ) = 1

)

select
    item_id,
    item_name,
    category,
    campus_id,
    supplier_id,
    quantity_on_hand,
    reorder_level,
    unit_cost,
    _load_batch_id,
    _loaded_at
from deduplicated
