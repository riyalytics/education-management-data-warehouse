with c as (select * from {{ ref('stg_campuses') }})
select
    md5(campus_id)          as campus_sk,
    campus_id,
    institution_id,
    campus_name,
    address,
    city,
    state,
    capacity
from c
