CREATE SCHEMA IF NOT EXISTS raw;

CREATE TABLE IF NOT EXISTS raw.raw_online_retail (
    source_file    TEXT        NOT NULL,
    source_row_id  INTEGER     NOT NULL,
    invoice_no     TEXT        NOT NULL,
    stock_code     TEXT        NOT NULL,
    description    TEXT,
    quantity       INTEGER     NOT NULL,
    invoice_date   TIMESTAMP   NOT NULL,
    unit_price     NUMERIC     NOT NULL,
    customer_id    INTEGER,
    country        TEXT        NOT NULL,
    ingested_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    PRIMARY KEY (source_file, source_row_id)
);
