-- Power BI source: Dashboard 5 — Faculty and Operations.
with hostel as (
    select institution_sk, sum(allocation_count) as allocations,
           sum(occupied_count) as occupied, sum(total_fee_value) as hostel_revenue
    from {{ ref('fact_hostel_occupancy') }} group by 1
),
transport as (
    select institution_sk, sum(allocation_count) as allocations,
           sum(total_fee_value) as transport_revenue
    from {{ ref('fact_transport_usage') }} group by 1
),
inv as (
    select supplier_sk, sum(purchase_value) as purchase_value
    from {{ ref('fact_inventory_movements') }} group by 1
),
inst as (select institution_sk, institution_name from {{ ref('dim_institution') }})
select
    inst.institution_name,
    h.allocations      as hostel_allocations,
    h.occupied         as hostel_occupied,
    round(h.hostel_revenue, 2)    as hostel_revenue,
    t.allocations      as transport_allocations,
    round(t.transport_revenue, 2) as transport_revenue
from inst
left join hostel h    on inst.institution_sk = h.institution_sk
left join transport t on inst.institution_sk = t.institution_sk
