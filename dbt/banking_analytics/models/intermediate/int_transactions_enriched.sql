select
    t.transaction_id,
    t.account_id,
    a.customer_id,
    t.transaction_type,
    t.amount,
    t.currency,
    t.status as transaction_status,
    t.merchant_category,
    t.event_timestamp,
    to_date(t.event_timestamp) as transaction_date,
    a.account_type,
    a.account_status,
    c.customer_status
from {{ ref('stg_transactions') }} as t
left join {{ ref('stg_accounts') }} as a
    on t.account_id = a.account_id
left join {{ ref('stg_customers') }} as c
    on a.customer_id = c.customer_id