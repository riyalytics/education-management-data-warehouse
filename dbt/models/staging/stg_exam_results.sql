-- Staging: exam_results
-- Typed, deduplicated, one row per business key. No business logic beyond
-- obvious derivations; everything else belongs in the core layer.
with source as (

    select * from {{ source('raw', 'exam_results') }}

),

deduplicated as (

    select *
    from source
    qualify row_number() over (
        partition by exam_result_id
        order by _loaded_at desc
    ) = 1

)

select
    exam_result_id,
    enrolment_id,
    student_id,
    course_id,
    term_id,
    exam_type,
    marks_obtained,
    max_marks,
    grade,
    grade_points,
    result_status,
    exam_date,
    ROUND(marks_obtained / NULLIF(max_marks, 0) * 100, 2) as score_pct,
    result_status = 'PASS' as is_pass,
    _load_batch_id,
    _loaded_at
from deduplicated
