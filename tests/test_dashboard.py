"""Dashboard query tests against docs/metric_definitions.md.

They need the PostgreSQL container running and the dbt models built.
"""

from datetime import date

import pytest
import queries
from db import connect

ALL_TIME = (date(2010, 12, 1), date(2011, 12, 9))
Q3 = (date(2011, 7, 1), date(2011, 9, 30))


@pytest.fixture(scope="module")
def conn():
    with connect() as connection:
        yield connection


def test_unfiltered_kpis_match_the_definitions(conn):
    """The five cards with no filters show the documented values."""
    kpis = queries.kpis(conn, *ALL_TIME)

    assert kpis["gross_sales"] == pytest.approx(10_325_657.95, abs=0.01)
    assert kpis["net_sales"] == pytest.approx(9_697_276.11, abs=0.01)
    assert kpis["orders"] == 19_865
    assert kpis["aov"] == pytest.approx(488.16, abs=0.01)
    assert kpis["units_sold"] == 5_561_420


@pytest.mark.parametrize(
    ("country", "net_sales", "orders"),
    [(None, 2_380_496.39, 4_637), ("United Kingdom", 1_981_099.98, 4_168)],
)
def test_filters_apply_to_kpis(conn, country, net_sales, orders):
    """Q3 2011, for all countries and for one, gives the values found in SQL."""
    kpis = queries.kpis(conn, *Q3, country)

    assert kpis["net_sales"] == pytest.approx(net_sales, abs=0.01)
    assert kpis["orders"] == orders


def test_customer_split_adds_up_to_identified_customers(conn):
    """The donut splits 4,337 customers into 1,501 new and 2,836 repeat."""
    assert queries.customer_split(conn, *ALL_TIME) == {"new": 1_501, "repeat": 2_836}


def test_top_products_ignore_manual_lines(conn):
    """The ranking has 10 products, led by the cakestand, without 'Manual'."""
    products = queries.top_products(conn, *ALL_TIME)["product"].tolist()

    assert len(products) == 10
    assert products[0] == "REGENCY CAKESTAND 3 TIER"
    assert "Manual" not in products


def test_day_without_sales_returns_zeros(conn):
    """A filter with no rows gives zero cards and an empty chart, not an error."""
    day = date(2010, 12, 25)

    kpis = queries.kpis(conn, day, day)

    assert (kpis["net_sales"], kpis["orders"], kpis["aov"]) == (0, 0, None)
    assert queries.monthly_net_sales(conn, day, day).empty
