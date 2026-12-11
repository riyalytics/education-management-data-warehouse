-- Staging: applications
-- Typed, deduplicated, one row per business key. No business logic beyond
-- obvious derivations; everything else belongs in the core layer.
with source as (

    select * from {{ source('raw', 'applications') }}

),

deduplicated as (

    select *
    from source
    qualify row_number() over (
        partition by application_id
        order by _loaded_at desc
    ) = 1

)

select
    application_id,
    applicant_first_name,
    applicant_last_name,
    institution_id,
    program_id,
    campaign_id,
    application_source,
    academic_year,
    applied_date,
    application_status,
    entrance_score,
    eligibility_verified,
    admission_date,
    application_status = 'ADMITTED' as is_admitted,
    _load_batch_id,
    _loaded_at
from deduplicated
