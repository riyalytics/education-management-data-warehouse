-- Staging: faculty_attendance
-- Typed, deduplicated, one row per business key. No business logic beyond
-- obvious derivations; everything else belongs in the core layer.
with source as (

    select * from {{ source('raw', 'faculty_attendance') }}

),

deduplicated as (

    select *
    from source
    qualify row_number() over (
        partition by faculty_attendance_id
        order by _loaded_at desc
    ) = 1

)

select
    faculty_attendance_id,
    employee_id,
    attendance_date,
    attendance_status,
    classes_taken,
    attendance_status = 'PRESENT' as is_present,
    _load_batch_id,
    _loaded_at
from deduplicated
