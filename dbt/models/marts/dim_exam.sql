with e as (select * from {{ ref('stg_exam_schedule') }})
select
    md5(exam_id)            as exam_sk,
    exam_id,
    course_id,
    term_id,
    exam_type,
    exam_date,
    max_marks,
    duration_minutes
from e
