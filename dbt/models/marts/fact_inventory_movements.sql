-- Fact: one row per stock movement. Grain = movement_id.
with m as (select * from {{ ref('stg_inventory_movements') }}),
sup as (select supplier_id, supplier_sk from {{ ref('dim_supplier') }}),
dates as (select date_sk, date_day from {{ ref('dim_date') }})

select
    m.movement_id,
    sup.supplier_sk,
    m.item_id,
    m.campus_id,
    d.date_sk                       as movement_date_sk,
    m.movement_type,
    m.quantity,
    m.unit_cost,
    m.movement_value,
    1                               as movement_count,
    iff(m.movement_type = 'PURCHASE', m.movement_value, 0) as purchase_value,
    iff(m.movement_type = 'ISSUE', abs(m.quantity), 0)     as issued_quantity
from m
left join sup on m.supplier_id = sup.supplier_id
left join dates d on m.movement_date = d.date_day
