-- Staging: placement_applications
-- Typed, deduplicated, one row per business key. No business logic beyond
-- obvious derivations; everything else belongs in the core layer.
with source as (

    select * from {{ source('raw', 'placement_applications') }}

),

deduplicated as (

    select *
    from source
    qualify row_number() over (
        partition by placement_id
        order by _loaded_at desc
    ) = 1

)

select
    placement_id,
    student_id,
    institution_id,
    program_id,
    company_id,
    company_name,
    industry,
    job_role,
    application_date,
    placement_status,
    package_lpa,
    offer_date,
    placement_status IN ('OFFERED', 'ACCEPTED') as is_placed,
    _load_batch_id,
    _loaded_at
from deduplicated
