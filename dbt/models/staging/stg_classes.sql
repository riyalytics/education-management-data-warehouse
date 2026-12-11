-- Staging: classes
-- Typed, deduplicated, one row per business key. No business logic beyond
-- obvious derivations; everything else belongs in the core layer.
with source as (

    select * from {{ source('raw', 'classes') }}

),

deduplicated as (

    select *
    from source
    qualify row_number() over (
        partition by class_id
        order by _loaded_at desc
    ) = 1

)

select
    class_id,
    course_id,
    term_id,
    faculty_employee_id,
    campus_id,
    section_code,
    capacity,
    delivery_mode,
    department_id,
    program_id,
    _load_batch_id,
    _loaded_at
from deduplicated
