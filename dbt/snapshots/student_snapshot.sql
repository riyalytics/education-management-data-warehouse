{% snapshot student_snapshot %}

{{
    config(
        target_schema='CORE',
        unique_key='student_id',
        strategy='check',
        check_cols=['program_id', 'student_status', 'category', 'campus_id'],
        invalidate_hard_deletes=true,
    )
}}

select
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
    institution_type
from {{ ref('stg_students') }}

{% endsnapshot %}
