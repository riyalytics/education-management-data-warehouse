-- Staging: exam_schedule
-- Typed, deduplicated, one row per business key. No business logic beyond
-- obvious derivations; everything else belongs in the core layer.
with source as (

    select * from {{ source('raw', 'exam_schedule') }}

),

deduplicated as (

    select *
    from source
    qualify row_number() over (
        partition by exam_id
        order by _loaded_at desc
    ) = 1

)

select
    exam_id,
    course_id,
    term_id,
    exam_type,
    exam_date,
    max_marks,
    duration_minutes,
    _load_batch_id,
    _loaded_at
from deduplicated
