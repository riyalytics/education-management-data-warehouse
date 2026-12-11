-- Staging: companies
-- Typed, deduplicated, one row per business key. No business logic beyond
-- obvious derivations; everything else belongs in the core layer.
with source as (

    select * from {{ source('raw', 'companies') }}

),

deduplicated as (

    select *
    from source
    qualify row_number() over (
        partition by company_id
        order by _loaded_at desc
    ) = 1

)

select
    company_id,
    company_name,
    industry,
    city,
    company_size,
    _load_batch_id,
    _loaded_at
from deduplicated
