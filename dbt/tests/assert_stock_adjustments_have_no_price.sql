-- Rule: every stock adjustment has a unit price of 0.
-- Expected: no rows. Any row returned breaks the rule.
select
    source_file,
    source_row_id,
    quantity,
    unit_price_gbp,
    is_stock_adjustment
from {{ ref('fact_sales') }}
where is_stock_adjustment and unit_price_gbp <> 0
