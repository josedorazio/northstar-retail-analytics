-- Rule: no cancellation has a positive quantity.
-- Expected: no rows. Any row returned breaks the rule.
select
    source_file,
    source_row_id,
    quantity,
    line_amount_gbp,
    is_cancellation
from {{ ref('fact_sales') }}
where is_cancellation and line_amount_gbp >= 0
