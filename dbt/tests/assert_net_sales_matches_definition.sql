-- Rule: net sales = gross sales + returns + discounts, as in docs/metric_definitions.md (9,697,276.11 GBP).
-- Expected: no rows. A returned row shows the value fact_sales gives, more than 0.01 away.
with net_sales as (

    select
        sum(line_amount_gbp) filter (
            where (
                line_category in ('product', 'manual')
                and not is_cancellation
                and quantity > 0
                and unit_price_gbp > 0
            )
            or is_return
            or line_category = 'discount'
        ) as net_sales_gbp
    from {{ ref('fact_sales') }}

)

select net_sales_gbp
from net_sales
where abs(coalesce(net_sales_gbp, 0) - 9697276.11) > 0.01
