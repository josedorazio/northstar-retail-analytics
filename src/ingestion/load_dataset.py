from pathlib import Path

import pandas as pd

DATA_FILE = Path(__file__).resolve().parents[2] / "data" / "Online Retail.xlsx"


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
    return df_tb


def main() -> None:
    # Temporary test code: move this into main()
    df = load()
    df_test = raw_online_retail_tb(df, DATA_FILE.name)
    print(df_test.info())
    print(df_test.head())
    print(df_test.isna().sum())


if __name__ == "__main__":
    main()
