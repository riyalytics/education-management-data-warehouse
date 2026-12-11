with modes as (
    select distinct payment_mode from {{ ref('stg_fee_transactions') }}
)
select
    md5(payment_mode)   as payment_method_sk,
    payment_mode,
    case payment_mode
        when 'UPI'        then 'Digital'
        when 'NETBANKING' then 'Digital'
        when 'CARD'       then 'Digital'
        when 'DD'         then 'Bank instrument'
        when 'CHEQUE'     then 'Bank instrument'
        when 'CASH'       then 'Cash'
        else 'Other'
    end             as payment_channel
from modes
