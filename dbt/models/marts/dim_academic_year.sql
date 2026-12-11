with a as (select * from {{ ref('stg_academic_years') }})
select
    md5(academic_year_id)   as academic_year_sk,
    academic_year_id,
    year_label,
    start_date,
    end_date,
    is_current
from a
