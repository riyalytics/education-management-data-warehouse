with c as (select * from {{ ref('stg_classes') }})
select
    md5(class_id)           as class_sk,
    class_id,
    course_id,
    term_id,
    faculty_employee_id,
    campus_id,
    section_code,
    capacity,
    delivery_mode,
    department_id,
    program_id
from c
