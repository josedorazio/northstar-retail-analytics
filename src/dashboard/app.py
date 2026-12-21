"""Northstar Retail sales dashboard.

Run from the repository root: uv run streamlit run src/dashboard/app.py
"""

import sys
from pathlib import Path

import altair as alt
import streamlit as st

sys.path.append(str(Path(__file__).parents[1] / "ingestion"))

import queries
from db import connect

BLUE, AQUA = "#2a78d6", "#1baf7a"
ALL = "All"


@st.cache_data(ttl=600)
def load(name: str, *args):
    """Run one function from queries.py and cache its result."""
    with connect() as conn:
        return getattr(queries, name)(conn, *args)


def compact(value: float, unit: str = "") -> str:
    """Shorten millions so the value fits in a card."""
    sign = "-" if value < 0 else ""
    if abs(value) >= 1_000_000:
        return f"{sign}{unit}{abs(value) / 1_000_000:,.2f}M"
    return f"{sign}{unit}{abs(value):,.0f}"


def bar_chart(data, category: str, value: str, title: str) -> alt.Chart:
    return (
        alt.Chart(data)
        .mark_bar(color=BLUE, cornerRadiusEnd=4)
        .encode(
            x=alt.X(f"{value}:Q", title=title, axis=alt.Axis(format="~s")),
            y=alt.Y(f"{category}:N", sort="-x", title=None),
            tooltip=[category, alt.Tooltip(f"{value}:Q", format=",.2f")],
        )
        .configure_axisY(labelLimit=320)
    )


def main() -> None:
    st.set_page_config(page_title="Northstar Retail sales", layout="wide")
    st.title("Northstar Retail · Sales overview")
    st.caption(
        "Independent portfolio project on the public UCI Online Retail dataset "
        "(historical data, GBP)."
    )

    first_day, last_day = load("date_bounds")
    dates = st.sidebar.date_input(
        "Date range",
        value=(first_day, last_day),
        min_value=first_day,
        max_value=last_day,
    )
    country = st.sidebar.selectbox("Country", [ALL, *load("countries")])

    if len(dates) != 2:
        st.info("Pick an end date.")
        return
    filters = (*dates, None if country == ALL else country)

    kpis = load("kpis", *filters)
    cards = [
        ("Gross sales", compact(kpis["gross_sales"], "£"), "£", 2),
        ("Net sales", compact(kpis["net_sales"], "£"), "£", 2),
        ("Orders", f"{kpis['orders']:,.0f}", "", 0),
        ("Average order value", f"£{kpis['aov']:,.2f}" if kpis["aov"] else "–", "", 0),
        ("Units sold", compact(kpis["units_sold"]), "", 0),
    ]
    keys = ["gross_sales", "net_sales", "orders", "aov", "units_sold"]
    for column, key, (label, value, unit, decimals) in zip(
        st.columns(len(cards)), keys, cards, strict=True
    ):
        exact = None if key == "aov" else f"{unit}{kpis[key]:,.{decimals}f}"
        column.metric(label, value, help=exact, border=True)

    monthly = load("monthly_net_sales", *filters)
    if monthly.empty:
        st.info("No data for these filters.")
        return

    st.subheader("Net sales by month")
    st.altair_chart(
        alt.Chart(monthly)
        .mark_line(point=True, color=BLUE)
        .encode(
            x=alt.X("yearmonth(month):O", title=None, axis=alt.Axis(labelAngle=0)),
            y=alt.Y("net_sales:Q", title="Net sales (£)", axis=alt.Axis(format="~s")),
            tooltip=[
                alt.Tooltip("yearmonth(month):O", title="Month"),
                alt.Tooltip("net_sales:Q", format=",.2f"),
            ],
        )
    )
    st.caption("The data ends on 9 December 2011, so that month is partial.")

    left, right = st.columns(2)
    with left:
        st.subheader("Net sales by country (top 8)")
        st.altair_chart(
            bar_chart(
                load("country_net_sales", *filters),
                "country",
                "net_sales",
                "Net sales (£)",
            )
        )
    with right:
        st.subheader("New vs repeat customers")
        split = load("customer_split", *filters)
        total = split["new"] + split["repeat"]
        if total:
            labels = {"Repeat (2+ orders)": "repeat", "New (1 order)": "new"}
            data = alt.Data(
                values=[
                    {
                        "type": label,
                        "customers": int(split[key]),
                        "share": float(split[key] / total),
                    }
                    for label, key in labels.items()
                ]
            )
            st.altair_chart(
                alt.Chart(data)
                .mark_arc(innerRadius=70)
                .encode(
                    theta="customers:Q",
                    color=alt.Color(
                        "type:N",
                        title=None,
                        scale=alt.Scale(domain=list(labels), range=[BLUE, AQUA]),
                        legend=alt.Legend(orient="bottom"),
                    ),
                    tooltip=[
                        "type:N",
                        alt.Tooltip("customers:Q", format=","),
                        alt.Tooltip("share:Q", format=".1%"),
                    ],
                )
            )
            st.caption(
                f"{total:,.0f} identified customers: {split['repeat']:,.0f} repeat "
                f"({split['repeat'] / total:.1%}), {split['new']:,.0f} new."
            )
        else:
            st.info("No identified customers for these filters.")

    st.subheader("Top 10 products by gross sales")
    st.altair_chart(
        bar_chart(
            load("top_products", *filters), "product", "gross_sales", "Gross sales (£)"
        )
    )


main()
