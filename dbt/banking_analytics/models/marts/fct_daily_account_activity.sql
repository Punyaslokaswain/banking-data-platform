select
    account_id,
    customer_id,
    transaction_date,
    count(*) as transaction_count,
    count_if(transaction_status = 'posted') as posted_transaction_count,

    sum(case
        when transaction_status = 'posted'
         and transaction_type = 'deposit'
        then amount else 0
    end) as posted_deposit_amount,

    sum(case
        when transaction_status = 'posted'
         and transaction_type in ('withdrawal', 'card_purchase')
        then amount else 0
    end) as posted_debit_amount,

    sum(case
        when transaction_status = 'posted'
         and transaction_type = 'transfer'
        then amount else 0
    end) as posted_transfer_amount,

    sum(case
        when transaction_status = 'posted'
         and transaction_type = 'deposit'
        then amount
        when transaction_status = 'posted'
         and transaction_type in ('withdrawal', 'card_purchase')
        then -amount
        else 0
    end) as known_net_movement

from {{ ref('fct_transactions') }}
group by account_id, customer_id, transaction_date