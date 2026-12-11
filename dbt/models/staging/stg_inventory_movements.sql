-- Staging: inventory_movements
-- Typed, deduplicated, one row per business key. No business logic beyond
-- obvious derivations; everything else belongs in the core layer.
with source as (

    select * from {{ source('raw', 'inventory_movements') }}

),

deduplicated as (

    select *
    from source
    qualify row_number() over (
        partition by movement_id
        order by _loaded_at desc
    ) = 1

)

select
    movement_id,
    item_id,
    campus_id,
    supplier_id,
    movement_type,
    quantity,
    unit_cost,
    movement_value,
    movement_date,
    purchase_order_ref,
    _load_batch_id,
    _loaded_at
from deduplicated
