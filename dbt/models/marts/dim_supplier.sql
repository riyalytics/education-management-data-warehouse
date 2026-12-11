with s as (select * from {{ ref('stg_suppliers') }})
select
    md5(supplier_id)    as supplier_sk,
    supplier_id,
    supplier_name,
    category,
    city,
    state,
    status
from s
