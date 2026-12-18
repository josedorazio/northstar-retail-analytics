"""Loader tests. They need the PostgreSQL container running.

Nothing is committed: each test rolls back, so loaded data is left untouched.
"""

import pandas as pd
import pytest
from db import connect
from load_dataset import create_table, load_raw, raw_online_retail_tb


@pytest.fixture
def conn():
    with connect() as connection:
        yield connection
        connection.rollback()


@pytest.fixture
def sample() -> pd.DataFrame:
    """Two identical source lines and one with no customer or description."""
    line = {
        "InvoiceNo": "536365",
        "StockCode": "85123A",
        "Description": "WHITE HANGING HEART T-LIGHT HOLDER",
        "Quantity": 6,
        "InvoiceDate": pd.Timestamp("2010-12-01 08:26"),
        "UnitPrice": 2.55,
        "CustomerID": 17850,
        "Country": "United Kingdom",
    }
    anonymous = line | {
        "InvoiceNo": "C536379",
        "Description": None,
        "Quantity": -1,
        "CustomerID": None,
    }
    source = pd.DataFrame([line, line, anonymous]).astype({"CustomerID": "Int64"})
    return raw_online_retail_tb(source, "sample.xlsx")


def test_second_load_does_not_duplicate_rows(conn, sample):
    """Loading the same data twice leaves one copy of it (idempotency).

    Input: three source rows, two of them identical, one without customer
    and description. They are loaded twice into raw.raw_online_retail.

    Expected output: three rows, not six.

        source_row_id | customer_id | description missing | unit_price
        1             | 17850       | False               | 2.55
        2             | 17850       | False               | 2.55
        3             | NULL        | True                | 2.55

    This also shows that identical source lines are both kept, missing
    values arrive as NULL and the price is not rounded.
    """
    create_table(conn)

    load_raw(conn, sample)
    load_raw(conn, sample)

    rows = conn.execute(
        """
        SELECT source_row_id, customer_id, description IS NULL, unit_price::text
        FROM raw.raw_online_retail
        ORDER BY source_row_id
        """
    ).fetchall()
    assert rows == [
        (1, 17850, False, "2.55"),
        (2, 17850, False, "2.55"),
        (3, None, True, "2.55"),
    ]
