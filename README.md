# Northstar Retail Analytics

PostgreSQL + dbt sales modelling with Streamlit & Power BI dashboards.

An end-to-end analytics backend for Northstar Retail, a fictional online retailer: raw transactions are loaded into PostgreSQL, modelled with dbt into tested sales metrics, and shown in a Streamlit and a Power BI dashboard reading from the same tables.

This is an independent portfolio project built on a public, historical dataset. It is not client work.

> **Status:** in progress. Setup instructions, architecture and screenshots will be added as the project is completed.

## Stack

Python 3.12 (uv) · PostgreSQL 16 · Docker Compose · dbt Core · Streamlit · Power BI · pytest · Ruff

## Data Licence & Attribution

This project uses the [Online Retail](https://archive.ics.uci.edu/dataset/352/online+retail) dataset from the UCI Machine Learning Repository, licensed under [Creative Commons Attribution 4.0 International (CC BY 4.0)](https://creativecommons.org/licenses/by/4.0/). The raw file is not included in this repository.

- **Creator:** Dr. Daqing Chen, School of Engineering, London South Bank University
- **Modifications:** none yet. Cleaning and modelling steps will be documented as they are applied.
- **Citation:** Chen, D. (2015). *Online Retail* [Dataset]. UCI Machine Learning Repository. https://doi.org/10.24432/C5BW33
