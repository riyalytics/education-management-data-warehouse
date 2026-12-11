-- Staging: guardians
-- Typed, deduplicated, one row per business key. No business logic beyond
-- obvious derivations; everything else belongs in the core layer.
with source as (

    select * from {{ source('raw', 'guardians') }}

),

deduplicated as (

    select *
    from source
    qualify row_number() over (
        partition by guardian_id
        order by _loaded_at desc
    ) = 1

)

select
    guardian_id,
    student_id,
    guardian_name,
    relation,
    phone,
    email,
    occupation,
    _load_batch_id,
    _loaded_at
from deduplicated
