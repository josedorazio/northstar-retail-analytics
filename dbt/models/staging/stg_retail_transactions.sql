-- One row per source line: renamed and cleaned, nothing filtered.
with source as (

    select * from {{ source('raw', 'raw_online_retail') }}

),

renamed as (

    select
        source_file,
        source_row_id,
        invoice_no,
        stock_code,
        description,
        quantity,
        invoice_date as invoiced_at,
        unit_price as unit_price_gbp,
        customer_id,
        country,
        ingested_at,
        -- Exact copy of an earlier line. The first one stays false.
        row_number() over (
            partition by invoice_no, stock_code, description, quantity,
                invoice_date, unit_price, customer_id, country
            order by source_file, source_row_id
        ) > 1 as is_duplicate
    from source

),

cleaned as (
    select
        source_file,
        source_row_id,
        nullif(trim(invoice_no), '') as invoice_no,
        upper(trim(stock_code)) as stock_code,
        nullif(trim(description), '') as description,
        quantity,
        invoiced_at,
        unit_price_gbp,
        quantity * unit_price_gbp as line_amount_gbp,
        customer_id,
        nullif(trim(country), '') as country,
        ingested_at,
        is_duplicate
    from renamed
),

flagged as (
    select
        *,
        invoice_no ilike 'c%' as is_cancellation,
        quantity < 0 and invoice_no not ilike 'c%' as is_stock_adjustment,
        invoice_no ilike 'a%' as is_bad_debt,
        unit_price_gbp = 0 as is_zero_price,
        -- Rules: docs/data_profile.md, "Special stock codes"
        case
            when stock_code in ('POST', 'DOT', 'C2') then 'shipping'
            when stock_code = 'D' then 'discount'
            when stock_code = 'M' then 'manual'
            when stock_code in ('AMAZONFEE', 'BANK CHARGES', 'CRUK', 'S', 'B') then 'non_sale'
            else 'product'
        end as line_category
    from cleaned
)

select * from flagged
