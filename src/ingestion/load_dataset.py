from pathlib import Path

import pandas as pd
from db import connect

DATA_FILE = Path(__file__).resolve().parents[2] / "data" / "Online Retail.xlsx"
SQL_FILE = Path(__file__).resolve().parent / "create_raw.sql"


def load() -> pd.DataFrame:
    if not DATA_FILE.exists():
        raise SystemExit(
            f"File not found: {DATA_FILE}. See README for the download step."
        )
    return pd.read_excel(
        DATA_FILE,
        dtype={
            "InvoiceNo": str,
            "StockCode": str,
            "Description": str,
            "CustomerID": "Int64",
        },
    )


def raw_online_retail_tb(df: pd.DataFrame, source_file: str) -> pd.DataFrame:
    df_tb = df.rename(
        columns={
            "InvoiceNo": "invoice_no",
            "StockCode": "stock_code",
            "Description": "description",
            "Quantity": "quantity",
            "InvoiceDate": "invoice_date",
            "UnitPrice": "unit_price",
            "CustomerID": "customer_id",
            "Country": "country",
        }
    )
    df_tb["source_file"] = source_file
    df_tb["source_row_id"] = df_tb.index + 1
    df_tb = df_tb.astype(object).where(df_tb.notna(), None)
    return df_tb


def create_table(conn) -> None:
    conn.execute(SQL_FILE.read_text(encoding="utf-8"))


def load_raw(conn, df: pd.DataFrame) -> None:
    conn.execute("TRUNCATE TABLE raw.raw_online_retail")
    columns = ", ".join(df.columns)
    sql = f"COPY raw.raw_online_retail ({columns}) FROM STDIN"
    with conn.cursor() as cur, cur.copy(sql) as copy:
        for row in df.itertuples(index=False, name=None):
            copy.write_row(row)


def main() -> None:
    df = raw_online_retail_tb(load(), DATA_FILE.name)
    with connect() as conn:
        create_table(conn)
        load_raw(conn, df)
        count = conn.execute("SELECT COUNT(*) FROM raw.raw_online_retail").fetchone()[0]
    print(f"Loaded {count} rows")


if __name__ == "__main__":
    main()
