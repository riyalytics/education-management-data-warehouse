-- Staging: courses
-- Typed, deduplicated, one row per business key. No business logic beyond
-- obvious derivations; everything else belongs in the core layer.
with source as (

    select * from {{ source('raw', 'courses') }}

),

deduplicated as (

    select *
    from source
    qualify row_number() over (
        partition by course_id
        order by _loaded_at desc
    ) = 1

)

select
    course_id,
    program_id,
    department_id,
    course_code,
    course_name,
    credits,
    semester_number,
    is_active,
    _load_batch_id,
    _loaded_at
from deduplicated
