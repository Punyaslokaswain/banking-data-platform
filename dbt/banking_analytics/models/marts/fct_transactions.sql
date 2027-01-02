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
    account_type,
    account_status,
    customer_status,
    transaction_status = 'posted' as is_posted,
    amount >= 1000 as is_high_value
from {{ ref('int_transactions_enriched') }}