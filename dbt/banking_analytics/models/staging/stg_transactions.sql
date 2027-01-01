with source_data as (

    select
        transaction_id,
        account_id,
        lower(trim(transaction_type)) as transaction_type,
        try_to_decimal(amount, 18, 2) as amount,
        upper(trim(currency)) as currency,
        lower(trim(status)) as status,
        coalesce(
            nullif(lower(trim(merchant_category)), ''),
            'unclassified'
        ) as merchant_category,
        try_to_timestamp_ntz(event_timestamp) as event_timestamp,
        try_to_timestamp_ntz(updated_at) as updated_at,
        _loaded_at
    from {{ source('banking_raw', 'transactions') }}

),

deduplicated as (

    select
        *,
        row_number() over (
            partition by transaction_id
            order by updated_at desc nulls last, _loaded_at desc
        ) as row_num
    from source_data

)

select
    transaction_id,
    account_id,
    transaction_type,
    amount,
    currency,
    status,
    merchant_category,
    event_timestamp,
    updated_at,
    _loaded_at
from deduplicated
where row_num = 1