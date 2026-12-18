# Data profile: Online Retail (raw)

Findings from profiling the source file before loading anything. Nothing here was cleaned or changed: raw stays raw, and every rule below is applied later in dbt staging.

- **Source:** `Online Retail.xlsx`, UCI Machine Learning Repository (dataset 352), CC BY 4.0. See the attribution in the README.
- **Script:** `src/ingestion/profile_dataset.py` (run from the repo root: `uv run python src/ingestion/profile_dataset.py`).
- **Profiled on:** 2026-12-17.

## Summary

| Check | Result |
|---|---|
| Rows / columns | 541,909 / 8 |
| Distinct invoices | 25,900 |
| Distinct products (`StockCode`) | 4,070 |
| Distinct customers (`CustomerID`) | 4,372 |
| Countries | 38 |
| Date range | 2010-12-01 08:26 to 2011-12-09 12:50 |
| Exact duplicate lines (2nd+ copies) | 5,268 (0.97%) |
| Lines without `CustomerID` | 135,080 (24.93%) |
| Lines without `Description` | 1,454 (0.27%) |
| Cancellation lines (`C` invoices) | 9,288 (1.71%) on 3,836 invoices |
| Negative quantity on non-`C` invoices | 1,336 (0.25%) |
| `UnitPrice` = 0 | 2,515 (0.46%) |
| `UnitPrice` < 0 | 2 |
| Special (non-product) stock codes | 2,916 lines (0.54%) |

## Columns and types

As read by `pandas.read_excel`.

| Column | pandas type | Nulls |
|---|---|---|
| `InvoiceNo` | object | 0 |
| `StockCode` | object | 0 |
| `Description` | object | 1,454 (0.27%) |
| `Quantity` | int64 | 0 |
| `InvoiceDate` | datetime64 | 0 |
| `UnitPrice` | float64 | 0 |
| `CustomerID` | float64 | 135,080 (24.93%) |
| `Country` | string | 0 |

`CustomerID` is a float only because of the nulls; the values are whole numbers.

## Findings

### 1. Invoice numbers are not all numeric
- 9,288 lines start with `C` (cancellations), on 3,836 distinct invoices. All of them have `Quantity` < 0; none are positive.
- 3 lines start with `A`. Their meaning is [to be confirmed] (not inspected yet).
- Everything else is numeric.

### 2. Negative quantities are not only cancellations
- `Quantity` < 0 on 10,624 lines: 9,288 on `C` invoices, **1,336 on non-`C` invoices**.
- Those 1,336 lines are not explained by the `C` prefix. What they are (stock adjustments, write-offs, other) is [to be confirmed]; inspect them before deciding the rule in M3.
- No line has `Quantity` = 0.
- Range: -80,995 to 80,995. The two extremes are the same size, which suggests an order and its cancellation [to be confirmed].

### 3. Prices
- `UnitPrice` = 0 on 2,515 lines; < 0 on 2 lines (minimum -11,062.06).
- Maximum is 38,970.00. Median is 2.08, so this is a very long tail; check what the large values are before treating them as errors.
- What the zero-price lines are (free items, samples, data errors) is [to be confirmed].

### 4. Duplicates
- 5,268 lines are an exact copy of an earlier line; 10,147 lines belong to some duplicate group.
- All 8 columns are identical, so no combination of source columns identifies a row. A source row identifier has to be created at load time.
- Whether these are real repeated scans or load errors cannot be known from the file. Raw keeps them; staging decides.

### 5. Missing customers
- 24.93% of lines have no `CustomerID`.
- Consequence: customer-based metrics (repeat customers, revenue per customer) cover only the lines with an ID. Revenue and order metrics can include all lines. This must be stated in the metric definitions.

### 6. Missing and inconsistent descriptions
- 1,454 lines have no `Description`.
- 650 stock codes appear with more than one distinct `Description`. A rule for which one wins is needed in `dim_product`.

### 7. Non-product stock codes
2,916 lines use codes that are not products. The meanings below are the likely reading of the code, [to be confirmed] against the data.

| Code | Lines | Likely meaning |
|---|---|---|
| `POST` | 1,256 | postage |
| `DOT` | 710 | dotcom postage |
| `M` | 571 | manual entry |
| `C2` | 144 | carriage |
| `D` | 77 | discount |
| `S` | 63 | samples |
| `BANK CHARGES` | 37 | bank charges |
| `AMAZONFEE` | 34 | Amazon fee |
| `CRUK` | 16 | charity |
| `PADS` | 4 | unclear |
| `B` | 3 | unclear |
| `m` | 1 | lowercase variant of `M` |

A further 21 distinct codes do not follow the usual product pattern (for example `DCGS0076`, `gift_0001_40`); not yet inspected.

These lines are in the revenue totals unless a rule excludes them. This is a metric-definition decision for M3.

### 8. Date range
- 2010-12-01 to 2011-12-09. December 2011 is a partial month (9 days), so month-over-month comparisons will be misleading for the last month.
- The file has no time zone.

## Implications for the raw table

Proposed, for the M2 decision. Raw stays raw, so these only affect how the table is shaped, not what is in it.

- **Row identifier:** create one at load time (1-based row position in the file). Needed because 5,268 lines are exact duplicates.
- **Lineage columns:** `source_file` and `loaded_at`.
- **Text vs typed:** `InvoiceNo` and `StockCode` must be `TEXT` (they contain letters). `CustomerID` should not be stored as `123.0`; store it without the decimal. Keep nulls as nulls.
- **Not done in raw:** removing duplicates, dropping `C` or special-code lines, fixing prices or descriptions, imputing customers.

## Open questions for M3 (staging and metrics)

1. What is the rule for the 1,336 negative-quantity lines on non-`C` invoices?
2. Are zero-price lines revenue? Are special codes (`POST`, `M`, `D`, ...) revenue?
3. Are exact duplicates removed, flagged or kept?
4. Which `Description` wins when a stock code has several?
5. Is a line without `CustomerID` a customer for "repeat customers"?
6. Where is revenue rounded?
