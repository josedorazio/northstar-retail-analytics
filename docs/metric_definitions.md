# Metric definitions

One definition per metric. dbt models, Streamlit and the DAX measures must all match this file. Data rules behind it: [data_profile.md](data_profile.md).

All metrics read `analytics.fact_sales` (one row per source invoice line, exact duplicates removed). Money is in GBP.

## Building blocks

| Term | Definition |
|---|---|
| Merchandise line | `line_category` is `product` or `manual` |
| Sale line | Merchandise line, `not is_cancellation`, `quantity > 0`, `unit_price_gbp > 0` |
| Identified customer | `customer_key <> md5('unknown')` |

## Metrics

Figures are for the whole dataset, with no filters.

| Metric | Definition | Value |
|---|---|---|
| Gross sales | Sum of `line_amount_gbp` over sale lines | 10,325,657.95 |
| Returns | Sum of `line_amount_gbp` where `is_return` (cancelled merchandise). Negative | -622,685.62 |
| Discounts | Sum of `line_amount_gbp` where `line_category = 'discount'`. Negative | -5,696.22 |
| Net sales | Gross sales + returns + discounts | 9,697,276.11 |
| Shipping revenue | Sum of `line_amount_gbp` where `line_category = 'shipping'`, cancellations included | 279,462.12 |
| Total revenue | Net sales + shipping revenue | 9,976,738.23 |
| Orders | Distinct `invoice_no` with at least one sale line | 19,865 |
| Average order value (AOV) | Net sales / orders. Shipping is not included | 488.16 |
| Units sold | Sum of `quantity` over sale lines with `line_category = 'product'` | 5,561,420 |
| Customers | Distinct identified customers with at least one sale line | 4,337 |
| Repeat customers | Identified customers with more than one order | 2,836 (65.39%) |
| New customers | Identified customers with exactly one order | 1,501 (34.61%) |

With date or country filters, orders are counted inside the filtered lines only. So a "new" customer has one order in the selection, which is not necessarily their first ever.

## Rules for edge cases

| Case | Rule |
|---|---|
| Lines without a customer ID | Count in every money, order and unit metric. Excluded from customer metrics |
| Cancellations (`C` invoices) | Never an order. Cancelled merchandise is a return |
| Stock adjustments (negative quantity, not cancelled) | Price is 0; excluded from units, orders and returns |
| Zero-price lines | No revenue; excluded from units and orders |
| Manual entries (`M`) | Follow the sign: cancelled lines are returns, the rest are sales. Kept out of product rankings |
| Fees, commissions, samples, bad debt (`non_sale`) | Excluded from every sales metric |
| Product rankings | `line_category = 'product'` only |
| Exact duplicate lines | Removed: lines equal in every source column count once. Flagged `is_duplicate` in staging, left out of `fact_sales`, kept in raw. The 5,268 extra copies are worth 21,740.98. The file cannot prove they are errors |
| Product description | Most frequent one on priced lines; latest date breaks ties; otherwise `Unknown` |
| Country | Filter on `fact_sales.country` (the order's country). `dim_customer.country` is only the latest one |
| Rounding | Nothing is rounded in the models. Round to 2 decimals when displaying |
| Dates | Invoice date, no time zone. Data runs from 2010-12-01 to 2011-12-09, so December 2011 is partial |

## Reconciliation to raw

| Step | Amount |
|---|---|
| Total revenue | 9,976,738.23 |
| Plus `non_sale` lines | -250,731.28 |
| Plus exact duplicate lines | 21,740.98 |
| `SUM(quantity * unit_price)` over `raw.raw_online_retail` | 9,747,747.93 |

## How these are checked

`dbt build` runs these tests from `dbt/tests/` on every build:

| Test | What must hold |
|---|---|
| `assert_row_counts_reconcile_to_raw` | Raw rows = `fact_sales` rows + excluded duplicate rows |
| `assert_revenue_reconciles_to_raw` | Raw total = `fact_sales` total + excluded duplicate total |
| `assert_returns_are_negative_cancellations` | Every return is a cancellation with a negative amount |
| `assert_cancellation_are_not_positive` | No cancellation has a positive quantity |
| `assert_stock_adjustments_have_no_price` | Every stock adjustment has a unit price of 0 |
| `assert_net_sales_matches_definition` | Net sales is 9,697,276.11 (within 0.01) |
| `assert_orders_match_definition` | Orders are 19,865 |

The marts also have `unique`, `not_null` and `relationships` tests on their keys.

Net sales and orders are checked by tests. The other metric values were last compared with `fact_sales` by hand on 2026-12-21.
