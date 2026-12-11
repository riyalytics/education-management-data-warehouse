-- Small static dimension: one row per fee category in use.
with fee_types as (
    select distinct fee_type from {{ ref('stg_fee_transactions') }}
)
select
    md5(fee_type)   as fee_type_sk,
    fee_type,
    case fee_type
        when 'TUITION'     then 'Recurring academic fee'
        when 'ADMISSION'   then 'One-time admission fee'
        when 'EXAMINATION' then 'Examination fee'
        when 'HOSTEL'      then 'Hostel and boarding'
        when 'TRANSPORT'   then 'Transport service'
        when 'LIBRARY'     then 'Library and resources'
        when 'LAB'         then 'Laboratory usage'
        when 'DEVELOPMENT' then 'Institutional development'
        else 'Other'
    end             as fee_type_description
from fee_types
