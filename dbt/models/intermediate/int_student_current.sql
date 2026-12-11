-- One row per student: the current SCD2 version. Facts join this for the
-- student's latest known attributes; fact_enrolment uses an as-of join
-- instead so historical facts keep the version that was true at the time.
with d as (
    select * from {{ ref('dim_student') }}
    where is_current
)

select
    student_id,
    student_sk,
    institution_id,
    campus_id,
    program_id,
    admission_year,
    student_status,
    category,
    institution_type
from d
qualify row_number() over (partition by student_id order by valid_from desc) = 1
