-- Staging: programs
-- Typed, deduplicated, one row per business key. No business logic beyond
-- obvious derivations; everything else belongs in the core layer.
with source as (

    select * from {{ source('raw', 'programs') }}

),

deduplicated as (

    select *
    from source
    qualify row_number() over (
        partition by program_id
        order by _loaded_at desc
    ) = 1

)

select
    program_id,
    institution_id,
    department_id,
    program_name,
    program_level,
    duration_years,
    total_credits,
    is_active,
    _load_batch_id,
    _loaded_at
from deduplicated
