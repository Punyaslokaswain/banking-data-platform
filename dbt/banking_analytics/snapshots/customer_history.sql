{% snapshot customer_history %}

{{
    config(
        target_schema='DEV_SNAPSHOTS',
        unique_key='customer_id',
        strategy='timestamp',
        updated_at='updated_at'
    )
}}

select *
from {{ ref('stg_customers') }}

{% endsnapshot %}