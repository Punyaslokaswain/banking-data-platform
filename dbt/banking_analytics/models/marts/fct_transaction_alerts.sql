select
    transaction_id,
    account_id,
    customer_id,
    transaction_type,
    amount,
    currency,
    transaction_status,
    merchant_category,
    event_timestamp,
    transaction_date,

    case
        when transaction_status = 'failed' then 'FAILED_TRANSACTION'
        when transaction_status = 'reversed' then 'REVERSED_TRANSACTION'
        when amount >= 1000 then 'HIGH_VALUE_TRANSACTION'
    end as alert_reason,

    case
        when transaction_status in ('failed', 'reversed')
          or amount >= 2000 then 'high'
        else 'medium'
    end as alert_severity

from {{ ref('fct_transactions') }}
where transaction_status in ('failed', 'reversed')
   or amount >= 1000