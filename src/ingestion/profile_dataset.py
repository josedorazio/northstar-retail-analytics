"""Profile the raw Online Retail file. Read-only: nothing is cleaned or loaded.

Run from the repo root:
    uv run python src/ingestion/profile_dataset.py
"""

from pathlib import Path

import pandas as pd

DATA_FILE = Path(__file__).resolve().parents[2] / "data" / "Online Retail.xlsx"

# StockCode values that are not plain products (checked in section 8)
SPECIAL_CODE_PATTERN = r"^(?:POST|D|M|DOT|CRUK|BANK CHARGES|AMAZONFEE|S|B|C2|PADS|m)$"


def section(title: str) -> None:
    print(f"\n=== {title} ===")


def load() -> pd.DataFrame:
    if not DATA_FILE.exists():
        raise SystemExit(
            f"File not found: {DATA_FILE}. See README for the download step."
        )
    return pd.read_excel(DATA_FILE)


def shape_and_types(df: pd.DataFrame) -> None:
    section("1. Rows, columns and types")
    print(f"Rows: {len(df):,}  Columns: {df.shape[1]}")
    print(df.dtypes.to_string())


def missing_values(df: pd.DataFrame) -> None:
    section("2. Nulls per column")
    missing = pd.DataFrame(
        {"count": df.isna().sum(), "pct": (df.isna().mean() * 100).round(2)}
    )
    print(missing.to_string())


def duplicates(df: pd.DataFrame) -> None:
    section("3. Exact duplicate lines")
    dupes = df.duplicated()
    print(f"Duplicate rows (2nd and later copies): {dupes.sum():,}")
    print(f"Rows involved in any duplicate group: {df.duplicated(keep=False).sum():,}")


def date_range(df: pd.DataFrame) -> None:
    section("4. Date range")
    dates = pd.to_datetime(df["InvoiceDate"])
    print(f"Min: {dates.min()}  Max: {dates.max()}")
    print(f"Distinct invoices: {df['InvoiceNo'].nunique():,}")


def cancellations(df: pd.DataFrame) -> None:
    section("5. Cancellation invoices (InvoiceNo starts with C)")
    invoice = df["InvoiceNo"].astype(str)
    is_c = invoice.str.startswith("C")
    print(f"C lines: {is_c.sum():,}  distinct C invoices: {invoice[is_c].nunique():,}")
    print(f"C lines with Quantity > 0: {(is_c & (df['Quantity'] > 0)).sum():,}")
    other_prefix = invoice[~invoice.str.fullmatch(r"\d+")]
    print(f"Non-numeric invoices: {other_prefix.str[0].value_counts().to_dict()}")


def quantity_and_price(df: pd.DataFrame) -> None:
    section("6. Quantity and UnitPrice")
    invoice = df["InvoiceNo"].astype(str)
    is_c = invoice.str.startswith("C")
    neg_qty = df["Quantity"] < 0
    print(f"Quantity < 0: {neg_qty.sum():,}")
    print(f"  on C invoices: {(neg_qty & is_c).sum():,}")
    print(f"  on NON-C invoices: {(neg_qty & ~is_c).sum():,}")
    print(f"Quantity = 0: {(df['Quantity'] == 0).sum():,}")
    print(f"UnitPrice < 0: {(df['UnitPrice'] < 0).sum():,}")
    print(f"UnitPrice = 0: {(df['UnitPrice'] == 0).sum():,}")
    print(df[["Quantity", "UnitPrice"]].describe().to_string())


def customers(df: pd.DataFrame) -> None:
    section("7. Customers")
    missing = df["CustomerID"].isna()
    print(f"Lines without CustomerID: {missing.sum():,} ({missing.mean() * 100:.2f}%)")
    print(f"Distinct CustomerID: {df['CustomerID'].nunique():,}")
    print(f"Distinct countries: {df['Country'].nunique()}")


def products(df: pd.DataFrame) -> None:
    section("8. Products and special stock codes")
    code = df["StockCode"].astype(str)
    print(f"Distinct StockCode: {code.nunique():,}")
    special = code.str.fullmatch(SPECIAL_CODE_PATTERN)
    print(f"Lines with special codes ({SPECIAL_CODE_PATTERN}): {special.sum():,}")
    print(code[special].value_counts().to_string())
    non_standard = code[~code.str.fullmatch(r"\d{5}[A-Za-z]{0,2}") & ~special]
    print(
        f"Other non-standard codes: {non_standard.nunique()} distinct, e.g. "
        f"{non_standard.drop_duplicates().head(10).tolist()}"
    )
    n_desc = df.groupby("StockCode")["Description"].nunique()
    print(f"StockCodes with more than one Description: {(n_desc > 1).sum():,}")
    print(f"Lines with missing Description: {df['Description'].isna().sum():,}")


def main() -> None:
    df = load()
    for check in (
        shape_and_types,
        missing_values,
        duplicates,
        date_range,
        cancellations,
        quantity_and_price,
        customers,
        products,
    ):
        check(df)


if __name__ == "__main__":
    main()
