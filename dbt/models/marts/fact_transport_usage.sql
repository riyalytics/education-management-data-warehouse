-- Fact: one row per transport allocation. Grain = transport_allocation_id.
with t as (select * from {{ ref('stg_transport_allocations') }}),
stu as (select student_id, student_sk from {{ ref('int_student_current') }}),
inst as (select institution_id, institution_sk from {{ ref('dim_institution') }})

select
    t.transport_allocation_id,
    stu.student_sk,
    inst.institution_sk,
    t.student_id,
    t.route_code,
    t.vehicle_type,
    t.stop_name,
    t.allocated_from,
    t.allocated_to,
    t.monthly_fee,
    t.is_active,
    1                               as allocation_count,
    iff(t.is_active, 1, 0)          as active_allocation_count,
    t.monthly_fee * greatest(datediff('month', t.allocated_from, t.allocated_to), 1) as total_fee_value
from t
left join stu on t.student_id = stu.student_id
left join inst on t.institution_id = inst.institution_id
