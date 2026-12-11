with d as (select * from {{ ref('stg_departments') }})
select
    md5(department_id)      as department_sk,
    department_id,
    institution_id,
    department_name,
    faculty_name,
    headcount_budget
from d
