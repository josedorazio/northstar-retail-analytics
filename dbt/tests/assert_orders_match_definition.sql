-- Rule: orders = distinct invoices with at least one sale line, as in docs/metric_definitions.md (19,865).
-- Expected: no rows. A returned row shows the count fact_sales gives.
with orders as (

    select count(distinct invoice_no) as order_count
    from {{ ref('fact_sales') }}
    where line_category in ('product', 'manual')
        and not is_cancellation
        and quantity > 0
        and unit_price_gbp > 0

)

select order_count
from orders
where order_count <> 19865
