-- Rule: raw revenue equals fact_sales revenue plus the revenue of the excluded duplicates.
-- Expected: no rows. A returned row shows the three totals that do not reconcile.
with raw_rows as 
(
    select sum(quantity * unit_price) as raw_sum from {{ source('raw', 'raw_online_retail') }}
),

fact_rows as (
    select sum(line_amount_gbp) as fact_sum from {{ ref('fact_sales') }}
),

duplicate_rows as ( 
    select sum(line_amount_gbp) as dup_sum from  {{ ref('stg_retail_transactions') }}
    where is_duplicate
),

final as (
    select * 
    from raw_rows 
    cross join fact_rows
    cross join duplicate_rows
)

select * from final
where raw_sum <> fact_sum + dup_sum