# Northstar Retail Analytics

PostgreSQL + dbt sales modelling with Streamlit & Power BI dashboards.

An end-to-end analytics backend for Northstar Retail, a fictional online retailer: raw transactions are loaded into PostgreSQL, modelled with dbt into tested sales metrics, and shown in a Streamlit and a Power BI dashboard reading from the same tables.

This is an independent portfolio project built on a public, historical dataset. It is not client work.

> **Status:** in progress. Data loading, the dbt models and both dashboards work; diagrams and screenshots will be added as the project is completed.

## Stack

Python 3.12 (uv) · PostgreSQL 16 · Docker Compose · dbt Core · Streamlit · Power BI · pytest · Ruff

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

## Data model

| Model | One row is |
|---|---|
| `stg_retail_transactions` | One source line, cleaned and flagged |
| `dim_date` | One day |
| `dim_product` | One stock code |
| `dim_customer` | One customer, plus one row for unidentified sales |
| `fact_sales` | One source line, exact duplicates removed |

Metrics are defined in [docs/metric_definitions.md](docs/metric_definitions.md), and the data findings behind them in [docs/data_profile.md](docs/data_profile.md).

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

## Data Licence & Attribution

This project uses the [Online Retail](https://archive.ics.uci.edu/dataset/352/online+retail) dataset from the UCI Machine Learning Repository, licensed under [Creative Commons Attribution 4.0 International (CC BY 4.0)](https://creativecommons.org/licenses/by/4.0/). The raw file is not included in this repository.

- **Creator:** Dr. Daqing Chen, School of Engineering, London South Bank University
- **Modifications:** the data is changed after loading; the raw table keeps it as published. Text is trimmed, stock codes are upper-cased, columns are renamed, and line amounts, flags and categories are added. Product descriptions are reduced to one per stock code and customers to their latest country. 5,268 exact duplicate lines are left out of `fact_sales`. Details in [docs/metric_definitions.md](docs/metric_definitions.md).
- **Citation:** Chen, D. (2015). *Online Retail* [Dataset]. UCI Machine Learning Repository. https://doi.org/10.24432/C5BW33
