-- Student dimension, SCD Type 2.
-- The earliest version is back-dated to the record's admission year so
-- enrolments that pre-date the first snapshot run still resolve.
with snap as (
    select * from {{ ref('student_snapshot') }}
),

ranked as (
    select
        *,
        row_number() over (partition by student_id order by dbt_valid_from) as version_number
    from snap
)

select
    dbt_scd_id                          as student_sk,
    student_id,
    institution_id,
    campus_id,
    program_id,
    first_name,
    last_name,
    full_name,
    gender,
    date_of_birth,
    email,
    phone,
    state,
    admission_year,
    student_status,
    category,
    institution_type,
    version_number,
    case
        when version_number = 1
            then to_timestamp(concat(admission_year::varchar, '-06-01 00:00:00'))
        else dbt_valid_from
    end                                 as valid_from,
    dbt_valid_to                        as valid_to,
    (dbt_valid_to is null)              as is_current,
    (student_status = 'ACTIVE')         as is_active
from ranked
