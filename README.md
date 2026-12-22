# Northstar Retail Analytics

Turning messy sales records into dashboards whose numbers agree — PostgreSQL + dbt modelling, shown in Power BI and Streamlit.

This is an independent portfolio project built on a public, historical dataset. Northstar Retail is a fictional online retailer. It is not client work.

## The problem

Northstar Retail's sales data is a raw transaction file of 541,909 lines, mixing sales with cancellations, stock adjustments, fees and duplicate lines. Nobody can answer basic questions with confidence: how are sales trending, which products and countries drive them, what is the average order worth, and how many customers come back?

This project turns that file into tested metrics with one written definition each, shown in two dashboards.

| Whole dataset (Dec 2010 to 9 Dec 2011) | |
|---|---|
| Net sales | £9,697,276 |
| Orders | 19,865 |
| Average order value | £488.16 |
| Repeat customers | 65.4% of 4,337 identified customers |

## Dashboards

Both dashboards read the same tested tables, so they always show the same numbers.

### Power BI — what managers see

Sales, orders and repeat customers at a glance.

![Power BI sales overview](docs/screenshots/power_bi.png)

[PDF export](powerbi/northstar-retail-analytics-pbi.pdf) · [Report file](powerbi/northstar-retail-analytics-pbi.pbix)

### Streamlit — the same numbers, interactive

Filter by date or country; the figures stay consistent with Power BI.

![Streamlit sales overview](docs/screenshots/streamlit.png)

## Architecture

```mermaid
flowchart LR
    X["UCI Online Retail<br/>.xlsx"] -->|Python loader| R["raw<br/>untouched rows"]
    R -->|dbt| S["staging<br/>cleaned and flagged"]
    S -->|dbt| A["analytics<br/>fact and dimensions"]
    A --> ST[Streamlit]
    A --> PB[Power BI]
```

PostgreSQL holds the `raw` and `analytics` schemas. Cleaning rules live in dbt; both dashboards read only the analytics tables.

### Lineage

The graph from `dbt docs`, from the raw table through staging to the analytics tables and the tests that check them:

![dbt lineage graph](docs/dbt-dag.png)

## Stack

Python 3.12 (uv) · PostgreSQL 16 · Docker Compose · dbt Core · Streamlit · Power BI · pytest · Ruff

## Data model

```mermaid
erDiagram
    dim_date ||--o{ fact_sales : date_key
    dim_product ||--o{ fact_sales : product_key
    dim_customer ||--o{ fact_sales : customer_key
    fact_sales {
        text invoice_no
        int date_key FK
        text product_key FK
        text customer_key FK
        text country
        int quantity
        numeric unit_price_gbp
        numeric line_amount_gbp
        boolean is_cancellation
        boolean is_return
        text line_category
    }
    dim_date {
        int date_key PK
        date date_day
        int year
        int month
    }
    dim_product {
        text product_key PK
        text stock_code
        text description
        text line_category
    }
    dim_customer {
        text customer_key PK
        int customer_id
        text country
    }
```

| Model | One row is |
|---|---|
| `stg_retail_transactions` | One source line, cleaned and flagged |
| `dim_date` | One day |
| `dim_product` | One stock code |
| `dim_customer` | One customer, plus one row for unidentified sales |
| `fact_sales` | One source line, exact duplicates removed |

Metrics are defined in [docs/metric_definitions.md](docs/metric_definitions.md), and the data findings behind them in [docs/data_profile.md](docs/data_profile.md).

## Getting started

**Prerequisites:** [Git](https://git-scm.com/), [Docker](https://docs.docker.com/get-docker/) with Compose, and [uv](https://docs.astral.sh/uv/).

1. Clone the repository and enter the folder:

   ```bash
   git clone https://github.com/josedorazio/northstar-retail-analytics.git
   cd northstar-retail-analytics
   ```

2. Create your local configuration and set your own database password in `.env` (the file is git-ignored):

   ```bash
   cp .env.example .env        # PowerShell: Copy-Item .env.example .env
   ```

3. Start PostgreSQL and wait until it reports `healthy`:

   ```bash
   docker compose up -d
   docker compose ps
   ```

4. Install the Python environment and the Git hooks:

   ```bash
   uv sync
   uv run pre-commit install
   ```

5. Check the database connection. It should print `Connection OK` followed by the PostgreSQL version:

   ```bash
   uv run python src/ingestion/check_connection.py
   ```

6. Download the dataset. Get the ZIP from the [UCI Online Retail page](https://archive.ics.uci.edu/dataset/352/online+retail), extract it, and save the file as `data/Online Retail.xlsx` (create the `data` folder; it is git-ignored).

7. Load the data into `raw.raw_online_retail`. Reading the Excel file can take a few minutes. It should print `Loaded 541909 rows`:

   ```bash
   uv run python src/ingestion/load_dataset.py
   ```

   Running it again replaces the rows, so it never duplicates them.

8. Build and test the dbt models in the `analytics` schema. It should end with `PASS=32` and `ERROR=0`:

   ```bash
   uv run --env-file .env dbt build --project-dir dbt --profiles-dir dbt
   ```

9. Open the Streamlit dashboard at <http://localhost:8501>:

   ```bash
   uv run streamlit run src/dashboard/app.py
   ```

   The Power BI report is in `powerbi/`; it needs Power BI Desktop and the same database.

**Useful commands**

| Goal | Command |
|---|---|
| Stop the database (data is kept) | `docker compose down` |
| Stop it and delete its data | `docker compose down -v` |
| Show database logs | `docker compose logs postgres` |
| Run the tests (database must be running) | `uv run pytest` |
| Lint and format | `uv run ruff check` and `uv run ruff format` |

**Troubleshooting**

- `set POSTGRES_PASSWORD in .env`: you skipped step 2.
- `connection refused`: the container is not running or `POSTGRES_PORT` in `.env` does not match. Run `docker compose ps`.
- `password authentication failed`: first check that no other PostgreSQL is using the port (a local installation usually takes 5432). If one is, set `POSTGRES_PORT=5433` in `.env` and run `docker compose up -d`. Otherwise the password in `.env` differs from the one the database was first created with: run `docker compose down -v`, then `docker compose up -d` (this deletes the data).

## Tests

| Command | What it checks |
|---|---|
| `dbt build` (step 8) | Keys and relationships, cancellation and return rules, net sales and orders, and that row counts and revenue reconcile with raw |
| `uv run pytest` | A second load adds no rows, and the dashboard queries return the documented values |

Revenue reconciles to the source to the penny: total revenue, plus excluded fees and adjustments, plus removed duplicates, equals the raw total. The steps are in [metric_definitions.md](docs/metric_definitions.md#reconciliation-to-raw).

## Known limitations

- The data is historical, and December 2011 has only nine days.
- About a quarter of raw lines have no customer ID. They count in sales, but not in customer metrics.
- "New" customer means one order within the selected filters, not a first-ever order.
- The source has no cost data, so there are no profit or margin figures.
- Removed duplicate lines are identical in every column, but the file cannot prove they are errors.
- The dashboards run locally; there is no hosted demo.

## Data Licence & Attribution

This project uses the [Online Retail](https://archive.ics.uci.edu/dataset/352/online+retail) dataset from the UCI Machine Learning Repository, licensed under [Creative Commons Attribution 4.0 International (CC BY 4.0)](https://creativecommons.org/licenses/by/4.0/). The raw file is not included in this repository.

- **Creator:** Dr. Daqing Chen, School of Engineering, London South Bank University
- **Modifications:** the data is changed after loading; the raw table keeps it as published. Text is trimmed, stock codes are upper-cased, columns are renamed, and line amounts, flags and categories are added. Product descriptions are reduced to one per stock code and customers to their latest country. 5,268 exact duplicate lines are left out of `fact_sales`. Details in [docs/metric_definitions.md](docs/metric_definitions.md).
- **Citation:** Chen, D. (2015). *Online Retail* [Dataset]. UCI Machine Learning Repository. https://doi.org/10.24432/C5BW33

## About the author

Built by Jose D'Orazio, analytics engineer (master's in Big Data, Data Science & AI). I help teams whose reports disagree: find why, fix the causes, and add checks so the numbers stay matched. More at [josedorazio.com](https://josedorazio.com).
