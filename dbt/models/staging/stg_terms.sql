-- Staging: terms
-- Typed, deduplicated, one row per business key. No business logic beyond
-- obvious derivations; everything else belongs in the core layer.
with source as (

    select * from {{ source('raw', 'terms') }}

),

deduplicated as (

    select *
    from source
    qualify row_number() over (
        partition by term_id
        order by _loaded_at desc
    ) = 1

)

select
    term_id,
    academic_year_id,
    term_name,
    start_date,
    end_date,
    census_date,
    academic_year,
    _load_batch_id,
    _loaded_at
from deduplicated
