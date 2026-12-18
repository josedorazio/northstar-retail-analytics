-- One row per stock code. Description: the most frequent one on priced lines, latest date on ties.
{{ config(materialized='table') }}

with lines as (

    select
        stock_code,
        description,
        invoiced_at,
        unit_price_gbp,
        line_category
    from {{ ref('stg_retail_transactions') }}

),

description_counts as (

    select
    stock_code,
    description,
    count(*) as count_descr,
    max(invoiced_at) as max_date
    from lines
    where unit_price_gbp > 0 and description is not null
    group by stock_code, description

),

ranked as (

    select 
        stock_code,
        description,
        row_number() over (partition by stock_code order by count_descr desc, max_date desc, description) as rn
    from description_counts

),

codes as (

    select distinct stock_code, line_category 
    from lines

)

select
    md5(codes.stock_code) as product_key,
    codes.stock_code,
    coalesce(ranked.description, 'Unknown') as description,
    codes.line_category
from codes
left join ranked
    on codes.stock_code = ranked.stock_code
    and ranked.rn = 1
