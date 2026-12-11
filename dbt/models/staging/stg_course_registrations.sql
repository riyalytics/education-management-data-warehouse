-- Staging: course_registrations
-- Typed, deduplicated, one row per business key. No business logic beyond
-- obvious derivations; everything else belongs in the core layer.
with source as (

    select * from {{ source('raw', 'course_registrations') }}

),

deduplicated as (

    select *
    from source
    qualify row_number() over (
        partition by enrolment_id
        order by _loaded_at desc
    ) = 1

)

select
    enrolment_id,
    student_id,
    course_id,
    class_id,
    term_id,
    academic_year,
    enrolled_date,
    enrolment_status,
    credits,
    enrolment_status IN ('ENROLLED', 'COMPLETED') as is_active_enrolment,
    _load_batch_id,
    _loaded_at
from deduplicated
