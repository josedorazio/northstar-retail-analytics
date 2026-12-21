-- One row per source invoice line, without exact duplicates. Keys are built the same way as in the dimensions.
{{ config(materialized='table') }}

select
    source_file,
    source_row_id,
    invoice_no,
    to_char(invoiced_at, 'YYYYMMDD')::int as date_key,
    md5(stock_code) as product_key,
    md5(coalesce(customer_id::text, 'unknown')) as customer_key,
    country,
    quantity,
    unit_price_gbp,
    line_amount_gbp,
    is_cancellation,
    is_stock_adjustment,
    is_bad_debt,
    is_zero_price,
    line_category,
    is_cancellation and line_category in ('product', 'manual') as is_return
from {{ ref('stg_retail_transactions') }}
where not is_duplicate
