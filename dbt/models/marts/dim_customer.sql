-- One row per customer (latest country), plus one row for lines without a customer ID.
{{ config(materialized='table') }}

with customer_countries as (

    select
        customer_id,
        country,
        max(invoiced_at) as last_invoiced_at
    from {{ ref('stg_retail_transactions') }}
    where customer_id is not null
    group by customer_id, country

),

ranked as (

    select
        customer_id,
        country,
        row_number() over (partition by customer_id order by last_invoiced_at desc, country) as rn
    from customer_countries

)

select
    md5(customer_id::text) as customer_key,
    customer_id,
    country
from ranked
where rn = 1

union all

select
    md5('unknown') as customer_key,
    null::integer as customer_id,
    'Unknown' as country
