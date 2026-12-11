-- Staging: campaigns
-- Typed, deduplicated, one row per business key. No business logic beyond
-- obvious derivations; everything else belongs in the core layer.
with source as (

    select * from {{ source('raw', 'campaigns') }}

),

deduplicated as (

    select *
    from source
    qualify row_number() over (
        partition by campaign_id
        order by _loaded_at desc
    ) = 1

)

select
    campaign_id,
    campaign_name,
    channel,
    academic_year,
    budget,
    duration_weeks,
    _load_batch_id,
    _loaded_at
from deduplicated
