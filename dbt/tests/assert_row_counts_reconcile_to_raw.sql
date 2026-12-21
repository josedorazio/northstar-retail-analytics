-- Rule: raw rows equal fact_sales rows plus the excluded duplicate rows.
-- Expected: no rows. A returned row shows the three counts that do not reconcile.
with raw_rows as 
(
    select count(*) as raw_count from {{ source('raw', 'raw_online_retail') }}
),

fact_rows as (
    select count(*) as fact_count from {{ ref('fact_sales') }}
),

duplicate_rows as ( 
    select count(*) as dup_count from  {{ ref('stg_retail_transactions') }}
    where is_duplicate
),

final as (
    select * 
    from raw_rows 
    cross join fact_rows
    cross join duplicate_rows
)

select * from final
where raw_count <> fact_count + dup_count