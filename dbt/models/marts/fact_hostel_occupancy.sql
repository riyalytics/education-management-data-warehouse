-- Fact: one row per hostel allocation. Grain = hostel_allocation_id.
with h as (select * from {{ ref('stg_hostel_allocations') }}),
stu as (select student_id, student_sk from {{ ref('int_student_current') }}),
inst as (select institution_id, institution_sk from {{ ref('dim_institution') }})

select
    h.hostel_allocation_id,
    stu.student_sk,
    inst.institution_sk,
    h.student_id,
    h.campus_id,
    h.block_name,
    h.room_number,
    h.allocated_from,
    h.allocated_to,
    h.monthly_fee,
    h.occupancy_status,
    1                               as allocation_count,
    iff(h.is_occupied, 1, 0)        as occupied_count,
    datediff('month', h.allocated_from, h.allocated_to) as months_allocated,
    h.monthly_fee * greatest(datediff('month', h.allocated_from, h.allocated_to), 1) as total_fee_value
from h
left join stu on h.student_id = stu.student_id
left join inst on h.institution_id = inst.institution_id
