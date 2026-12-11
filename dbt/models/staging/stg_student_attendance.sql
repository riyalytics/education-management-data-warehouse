-- Staging: student_attendance
-- Typed, deduplicated, one row per business key. No business logic beyond
-- obvious derivations; everything else belongs in the core layer.
with source as (

    select * from {{ source('raw', 'student_attendance') }}

),

deduplicated as (

    select *
    from source
    qualify row_number() over (
        partition by attendance_id
        order by _loaded_at desc
    ) = 1

)

select
    attendance_id,
    enrolment_id,
    student_id,
    class_id,
    term_id,
    session_date,
    attendance_status,
    session_number,
    attendance_status = 'PRESENT' as is_present,
    _load_batch_id,
    _loaded_at
from deduplicated
