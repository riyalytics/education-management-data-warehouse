-- Staging: employees
-- Typed, deduplicated, one row per business key. No business logic beyond
-- obvious derivations; everything else belongs in the core layer.
with source as (

    select * from {{ source('raw', 'employees') }}

),

deduplicated as (

    select *
    from source
    qualify row_number() over (
        partition by employee_id
        order by _loaded_at desc
    ) = 1

)

select
    employee_id,
    institution_id,
    department_id,
    first_name,
    last_name,
    designation,
    employee_type,
    employment_type,
    hire_date,
    monthly_salary,
    employee_status,
    first_name || ' ' || last_name as full_name,
    employee_status = 'ACTIVE' as is_active,
    _load_batch_id,
    _loaded_at
from deduplicated
