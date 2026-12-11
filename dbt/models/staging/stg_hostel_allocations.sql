-- Staging: hostel_allocations
-- Typed, deduplicated, one row per business key. No business logic beyond
-- obvious derivations; everything else belongs in the core layer.
with source as (

    select * from {{ source('raw', 'hostel_allocations') }}

),

deduplicated as (

    select *
    from source
    qualify row_number() over (
        partition by hostel_allocation_id
        order by _loaded_at desc
    ) = 1

)

select
    hostel_allocation_id,
    student_id,
    institution_id,
    campus_id,
    block_name,
    room_number,
    bed_code,
    allocated_from,
    allocated_to,
    monthly_fee,
    occupancy_status,
    occupancy_status = 'OCCUPIED' as is_occupied,
    _load_batch_id,
    _loaded_at
from deduplicated
