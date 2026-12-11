with c as (select * from {{ ref('stg_courses') }})
select
    md5(course_id)          as course_sk,
    course_id,
    program_id,
    department_id,
    course_code,
    course_name,
    credits,
    semester_number,
    is_active
from c
