-- Institution dimension, Type 1.
with s as (select * from {{ ref('stg_institutions') }})
select
    md5(institution_id)                             as institution_sk,
    institution_id,
    institution_name,
    institution_type,
    state,
    city,
    established_year,
    affiliation,
    is_active,
    datediff('year', to_date(established_year::varchar, 'YYYY'), current_date()) as years_established
from s
