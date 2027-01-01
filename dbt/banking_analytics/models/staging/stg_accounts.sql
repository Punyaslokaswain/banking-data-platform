select
    account_id,
    customer_id,
    lower(trim(account_type)) as account_type,
    lower(trim(account_status)) as account_status,
    try_to_timestamp_ntz(opened_at) as opened_at,
    upper(trim(currency)) as currency,
    _loaded_at
from {{ source('banking_raw', 'accounts') }}
qualify row_number() over (
    partition by account_id
    order by _loaded_at desc
) = 1