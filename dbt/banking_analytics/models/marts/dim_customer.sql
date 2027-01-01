select
    customer_id,
    first_name,
    last_name,
    concat(first_name, ' ', last_name) as full_name,
    email,
    customer_status,
    created_at,
    updated_at
from {{ ref('stg_customers') }}