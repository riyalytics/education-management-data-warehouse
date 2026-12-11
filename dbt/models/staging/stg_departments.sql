-- Staging: departments
-- Typed, deduplicated, one row per business key. No business logic beyond
-- obvious derivations; everything else belongs in the core layer.
with source as (

    select * from {{ source('raw', 'departments') }}

),

deduplicated as (

    select *
    from source
    qualify row_number() over (
        partition by department_id
        order by _loaded_at desc
    ) = 1

)

select
    department_id,
    institution_id,
    department_name,
    faculty_name,
    headcount_budget,
    _load_batch_id,
    _loaded_at
from deduplicated
