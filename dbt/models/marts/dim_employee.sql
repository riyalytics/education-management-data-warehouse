with e as (select * from {{ ref('stg_employees') }})
select
    md5(employee_id)        as employee_sk,
    employee_id,
    institution_id,
    department_id,
    first_name,
    last_name,
    full_name,
    designation,
    employee_type,
    employment_type,
    hire_date,
    monthly_salary,
    employee_status,
    is_active,
    datediff('month', hire_date, current_date()) as tenure_months
from e
