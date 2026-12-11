-- Staging: transport_allocations
-- Typed, deduplicated, one row per business key. No business logic beyond
-- obvious derivations; everything else belongs in the core layer.
with source as (

    select * from {{ source('raw', 'transport_allocations') }}

),

deduplicated as (

    select *
    from source
    qualify row_number() over (
        partition by transport_allocation_id
        order by _loaded_at desc
    ) = 1

)

select
    transport_allocation_id,
    student_id,
    institution_id,
    route_code,
    vehicle_type,
    stop_name,
    allocated_from,
    allocated_to,
    monthly_fee,
    is_active,
    _load_batch_id,
    _loaded_at
from deduplicated
