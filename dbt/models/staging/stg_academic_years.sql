-- Staging: academic_years
-- Typed, deduplicated, one row per business key. No business logic beyond
-- obvious derivations; everything else belongs in the core layer.
with source as (

    select * from {{ source('raw', 'academic_years') }}

),

deduplicated as (

    select *
    from source
    qualify row_number() over (
        partition by academic_year_id
        order by _loaded_at desc
    ) = 1

)

select
    academic_year_id,
    year_label,
    start_date,
    end_date,
    is_current,
    _load_batch_id,
    _loaded_at
from deduplicated
