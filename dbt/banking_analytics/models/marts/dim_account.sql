select
    a.account_id,
    a.customer_id,
    c.full_name as customer_name,
    c.customer_status,
    a.account_type,
    a.account_status,
    a.currency,
    a.opened_at
from {{ ref('stg_accounts') }} as a
left join {{ ref('dim_customer') }} as c
    on a.customer_id = c.customer_id