-- Staging: lms_activity
-- Typed, deduplicated, one row per business key. No business logic beyond
-- obvious derivations; everything else belongs in the core layer.
with source as (

    select * from {{ source('raw', 'lms_activity') }}

),

deduplicated as (

    select *
    from source
    qualify row_number() over (
        partition by lms_activity_id
        order by _loaded_at desc
    ) = 1

)

select
    lms_activity_id,
    student_id,
    course_id,
    class_id,
    term_id,
    activity_type,
    activity_date,
    duration_minutes,
    completion_flag,
    score,
    _load_batch_id,
    _loaded_at
from deduplicated
