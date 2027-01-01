select
    customer_id,
    trim(first_name) as first_name,
    trim(last_name) as last_name,
    lower(trim(email)) as email,
    lower(trim(customer_status)) as customer_status,
    try_to_timestamp_ntz(created_at) as created_at,
    try_to_timestamp_ntz(updated_at) as updated_at,
    _loaded_at
from {{ source('banking_raw', 'customers') }}
qualify row_number() over (
    partition by customer_id
    order by try_to_timestamp_ntz(updated_at) desc nulls last, _loaded_at desc
) = 1