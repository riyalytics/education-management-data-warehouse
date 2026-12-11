with p as (select * from {{ ref('stg_programs') }})
select
    md5(program_id)         as program_sk,
    program_id,
    institution_id,
    department_id,
    program_name,
    program_level,
    duration_years,
    total_credits,
    is_active
from p
