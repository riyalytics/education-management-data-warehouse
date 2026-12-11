-- Faculty is a conformed subset of the employee dimension (role-playing).
with e as (
    select * from {{ ref('dim_employee') }}
    where employee_type = 'FACULTY'
)
select
    employee_sk             as faculty_sk,
    employee_id             as faculty_id,
    institution_id,
    department_id,
    full_name               as faculty_name,
    designation,
    employment_type,
    hire_date,
    is_active
from e
