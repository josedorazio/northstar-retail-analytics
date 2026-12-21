"""Dashboard queries on the analytics tables. Rules: docs/metric_definitions.md."""

from datetime import date

import pandas as pd
import psycopg

# Filtered fact lines with the sale and net sales rules, written once.
LINES = """
with lines as (
    select
        f.*,
        d.date_day,
        f.line_category in ('product', 'manual')
            and not f.is_cancellation
            and f.quantity > 0
            and f.unit_price_gbp > 0 as is_sale
    from analytics.fact_sales f
    join analytics.dim_date d using (date_key)
    where d.date_day between %(start)s and %(end)s
        and (%(country)s::text is null or f.country = %(country)s)
),
sales as (
    select
        *,
        case
            when is_sale or is_return or line_category = 'discount'
            then line_amount_gbp
        end as net_amount_gbp
    from lines
)
"""


def fetch(conn: psycopg.Connection, sql: str, params: dict | None = None):
    """Run a query and return a DataFrame, with NUMERIC columns as floats."""
    with conn.cursor() as cur:
        cur.execute(sql, params)
        columns = [column.name for column in cur.description]
        frame = pd.DataFrame(cur.fetchall(), columns=columns)
        numeric = [c.name for c in cur.description if c.type_code == 1700]
    return frame.astype({name: float for name in numeric})


def _filtered(conn, select: str, start: date, end: date, country: str | None):
    params = {"start": start, "end": end, "country": country}
    return fetch(conn, LINES + select, params)


def date_bounds(conn) -> tuple[date, date]:
    row = fetch(
        conn,
        """
        select min(d.date_day) as first_day, max(d.date_day) as last_day
        from analytics.fact_sales f
        join analytics.dim_date d using (date_key)
        """,
    ).iloc[0]
    return row.first_day, row.last_day


def countries(conn) -> list[str]:
    sql = "select distinct country from analytics.fact_sales order by country"
    return fetch(conn, sql).country.dropna().tolist()


def kpis(conn, start, end, country=None) -> dict:
    row = _filtered(
        conn,
        """
        select
            coalesce(sum(line_amount_gbp) filter (where is_sale), 0) as gross_sales,
            coalesce(sum(net_amount_gbp), 0) as net_sales,
            count(distinct invoice_no) filter (where is_sale) as orders,
            coalesce(sum(quantity) filter (
                where is_sale and line_category = 'product'
            ), 0) as units_sold
        from sales
        """,
        start,
        end,
        country,
    ).to_dict("records")[0]
    row["aov"] = row["net_sales"] / row["orders"] if row["orders"] else None
    return row


def monthly_net_sales(conn, start, end, country=None) -> pd.DataFrame:
    return _filtered(
        conn,
        """
        select
            date_trunc('month', date_day)::date as month,
            sum(net_amount_gbp) as net_sales
        from sales
        group by 1
        having sum(net_amount_gbp) is not null
        order by 1
        """,
        start,
        end,
        country,
    )


def country_net_sales(conn, start, end, country=None) -> pd.DataFrame:
    return _filtered(
        conn,
        """
        select country, sum(net_amount_gbp) as net_sales
        from sales
        group by country
        having sum(net_amount_gbp) is not null
        order by net_sales desc
        limit 8
        """,
        start,
        end,
        country,
    )


def top_products(conn, start, end, country=None) -> pd.DataFrame:
    return _filtered(
        conn,
        """
        select p.description as product, sum(s.line_amount_gbp) as gross_sales
        from sales s
        join analytics.dim_product p using (product_key)
        where s.is_sale and s.line_category = 'product'
        group by p.product_key, p.description
        order by gross_sales desc
        limit 10
        """,
        start,
        end,
        country,
    )


def customer_split(conn, start, end, country=None) -> dict:
    """New = one order within the filters, repeat = more than one."""
    return _filtered(
        conn,
        """
        , per_customer as (
            select customer_key, count(distinct invoice_no) as orders
            from sales
            where is_sale and customer_key <> md5('unknown')
            group by customer_key
        )
        select
            count(*) filter (where orders = 1) as new,
            count(*) filter (where orders > 1) as repeat
        from per_customer
        """,
        start,
        end,
        country,
    ).to_dict("records")[0]
