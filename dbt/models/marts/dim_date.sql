-- One row per day between the first and last invoice, including days without sales.
{{ config(materialized='table') }}

with bounds as (

    select
        min(invoiced_at)::date as min_date,
        max(invoiced_at)::date as max_date
    from {{ ref('stg_retail_transactions') }}

),

days as (

    select
        generate_series(min_date, max_date, interval '1 day')::date as date_day
    from bounds

)

select
    to_char(date_day, 'YYYYMMDD')::int as date_key,
    date_day,
    extract(year from date_day)::int as year,
    extract(quarter from date_day)::int as quarter,
    extract(month from date_day)::int as month,
    to_char(date_day, 'FMMonth') as month_name,
    extract(week from date_day)::int as iso_week,
    extract(isodow from date_day)::int as weekday_number,
    to_char(date_day, 'FMDay') as weekday_name
from days
