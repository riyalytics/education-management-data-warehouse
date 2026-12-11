-- Staging: students
-- Typed, deduplicated, one row per business key. No business logic beyond
-- obvious derivations; everything else belongs in the core layer.
with source as (

    select * from {{ source('raw', 'students') }}

),

deduplicated as (

    select *
    from source
    qualify row_number() over (
        partition by student_id
        order by _loaded_at desc
    ) = 1

)

select
    student_id,
    institution_id,
    campus_id,
    program_id,
    first_name,
    last_name,
    gender,
    date_of_birth,
    email,
    phone,
    state,
    admission_year,
    student_status,
    category,
    institution_type,
    first_name || ' ' || last_name as full_name,
    student_status = 'ACTIVE' as is_active,
    _load_batch_id,
    _loaded_at
from deduplicated
