-- Rule: every return is a cancellation with a negative amount.
-- Expected: no rows. Any row returned breaks the rule.
with cancellation_test as (
    select 
        source_file, 
        source_row_id, 
        quantity, 
        line_amount_gbp,
        is_cancellation
    from {{ ref('fact_sales') }}
    where is_return and (not is_cancellation or line_amount_gbp >= 0)
)

select * from cancellation_test
