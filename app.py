import io
from datetime import datetime

import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st


# -----------------------------
# Page config (professional look)
# -----------------------------
st.set_page_config(
    page_title="Sales & Revenue Analysis Dashboard",
    page_icon="📈",
    layout="wide",
    initial_sidebar_state="expanded",
)


# -----------------------------
# Constants
# -----------------------------
REQUIRED_COLUMNS = [
    "Order_ID",
    "Order_Date",
    "Product",
    "Category",
    "Region",
    "Quantity",
    "Unit_Price",
    "Revenue",
]


# -----------------------------
# Helper functions
# -----------------------------
def _to_datetime_safe(series: pd.Series) -> pd.Series:
    """Parse dates robustly; invalid parsing becomes NaT."""
    return pd.to_datetime(series, errors="coerce")


def load_and_clean_data(uploaded_file) -> pd.DataFrame:
    """Load CSV/Excel into a clean DataFrame with required columns.

    Cleaning steps:
    - Validate required columns
    - Parse Order_Date
    - Coerce numeric columns
    - Drop rows where Order_Date is missing (after parsing)
    - Remove exact duplicate orders

    Raises:
        ValueError with a user-friendly message.
    """

    if uploaded_file is None:
        raise ValueError("No file uploaded.")

    file_name = uploaded_file.name.lower()

    try:
        if file_name.endswith(".csv"):
            df = pd.read_csv(uploaded_file)
        elif file_name.endswith((".xlsx", ".xls")):
            # Excel may contain multiple sheets; default to first.
            df = pd.read_excel(uploaded_file)
        else:
            raise ValueError("Unsupported file type. Please upload a CSV or Excel file.")
    except Exception as e:
        raise ValueError(f"Failed to read file. Error: {e}")

    if df is None or df.empty:
        raise ValueError("Uploaded file is empty or could not be parsed.")

    missing = [c for c in REQUIRED_COLUMNS if c not in df.columns]
    if missing:
        raise ValueError(
            "Missing required columns: "
            + ", ".join(missing)
            + ". Please ensure your file contains all required columns: "
            + ", ".join(REQUIRED_COLUMNS)
        )

    df = df.copy()

    # Parse and clean
    df["Order_Date"] = _to_datetime_safe(df["Order_Date"])
    df = df.dropna(subset=["Order_Date"])

    numeric_cols = ["Quantity", "Unit_Price", "Revenue"]
    for col in numeric_cols:
        df[col] = pd.to_numeric(df[col], errors="coerce")

    df = df.dropna(subset=numeric_cols)

    # Standardize strings
    for col in ["Product", "Category", "Region", "Order_ID"]:
        df[col] = df[col].astype(str).str.strip()

    # Remove duplicates (same Order_ID)
    if "Order_ID" in df.columns:
        df = df.drop_duplicates(subset=["Order_ID"], keep="first")

    # Optional: if Revenue is inconsistent with Quantity * Unit_Price, you can correct it.
    # Here we trust provided Revenue but ensure it's numeric.

    return df


def filter_data(df: pd.DataFrame, start_date, end_date, categories, regions, product) -> pd.DataFrame:
    """Apply sidebar filters."""
    if start_date is not None:
        df = df[df["Order_Date"] >= pd.to_datetime(start_date)]
    if end_date is not None:
        df = df[df["Order_Date"] <= pd.to_datetime(end_date)]

    if categories:
        df = df[df["Category"].isin(categories)]

    if regions:
        df = df[df["Region"].isin(regions)]

    if product and product != "All":
        df = df[df["Product"] == product]

    return df


def kpi_metrics(df: pd.DataFrame) -> dict:
    """Compute KPI metrics for the filtered dataset."""
    total_sales = df["Revenue"].sum()
    total_revenue = df["Revenue"].sum()
    total_orders = df["Order_ID"].nunique()
    avg_order_value = df["Revenue"].mean() if not df.empty else 0

    return {
        "Total Sales": total_sales,
        "Total Revenue": total_revenue,
        "Total Orders": total_orders,
        "Average Order Value": avg_order_value,
    }


def format_currency(x: float) -> str:
    return f"${x:,.2f}"


def format_int(x: float) -> str:
    return f"{int(x):,}"


# -----------------------------
# Chart functions (Plotly only)
# -----------------------------

def monthly_revenue_trend(df: pd.DataFrame):
    d = df.copy()
    d["Month"] = d["Order_Date"].dt.to_period("M").astype(str)
    agg = d.groupby("Month", as_index=False)["Revenue"].sum().sort_values("Month")

    fig = px.line(
        agg,
        x="Month",
        y="Revenue",
        markers=True,
        title="Monthly Revenue Trend",
        labels={"Revenue": "Revenue", "Month": "Month"},
    )
    fig.update_traces(line=dict(width=3), hovertemplate="$%{y:,.2f}<extra></extra>")
    fig.update_layout(
        template="plotly_white",
        margin=dict(l=10, r=10, t=60, b=10),
        height=360,
    )
    return fig


def sales_by_category(df: pd.DataFrame):
    d = df.copy()
    agg = d.groupby("Category", as_index=False)["Revenue"].sum().sort_values("Revenue", ascending=False)

    fig = px.bar(
        agg,
        x="Category",
        y="Revenue",
        title="Revenue by Category",
        labels={"Revenue": "Revenue", "Category": "Category"},
    )
    fig.update_traces(hovertemplate="$%{y:,.2f}<extra></extra>")
    fig.update_layout(
        template="plotly_white",
        margin=dict(l=10, r=10, t=60, b=10),
        height=360,
        xaxis_tickangle=-35,
    )
    return fig


def top_10_products_by_revenue(df: pd.DataFrame):
    agg = (
        df.groupby("Product", as_index=False)["Revenue"]
        .sum()
        .sort_values("Revenue", ascending=False)
        .head(10)
        .sort_values("Revenue", ascending=True)
    )

    fig = px.bar(
        agg,
        x="Revenue",
        y="Product",
        orientation="h",
        title="Top 10 Products by Revenue",
        labels={"Revenue": "Revenue", "Product": "Product"},
    )
    fig.update_traces(hovertemplate="$%{x:,.2f}<extra></extra>")
    fig.update_layout(
        template="plotly_white",
        margin=dict(l=10, r=10, t=60, b=10),
        height=420,
    )
    return fig


def revenue_distribution_by_region(df: pd.DataFrame):
    agg = df.groupby("Region", as_index=False)["Revenue"].sum().sort_values("Revenue", ascending=False)
    fig = px.pie(
        agg,
        values="Revenue",
        names="Region",
        title="Revenue Distribution by Region",
        hole=0.35,
    )
    fig.update_traces(hovertemplate="$%{value:,.2f} (%{percent})<extra></extra>")
    fig.update_layout(template="plotly_white", margin=dict(l=10, r=10, t=60, b=10), height=360)
    return fig


def revenue_vs_quantity(df: pd.DataFrame):
    fig = px.scatter(
        df,
        x="Quantity",
        y="Revenue",
        color="Category",
        size="Unit_Price",
        hover_data=["Order_ID", "Product", "Region", "Unit_Price"],
        title="Revenue vs Quantity Sold",
        labels={"Quantity": "Quantity", "Revenue": "Revenue"},
    )
    fig.update_traces(marker=dict(opacity=0.75), hovertemplate="$%{y:,.2f}<extra></extra>")
    fig.update_layout(template="plotly_white", margin=dict(l=10, r=10, t=60, b=10), height=400)
    return fig


# -----------------------------
# UI
# -----------------------------

def main():
    st.title("📈 Sales & Revenue Analysis Dashboard")
    st.caption("Upload your data and explore KPIs and revenue performance with interactive filters.")

    st.sidebar.header("Upload Dataset")
    uploaded_file = st.sidebar.file_uploader(
        "Upload CSV or Excel file",
        type=["csv", "xlsx", "xls"],
        help="Dataset must include: Order_ID, Order_Date, Product, Category, Region, Quantity, Unit_Price, Revenue",
    )

    df = None
    if uploaded_file is not None:
        with st.spinner("Loading and cleaning data..."):
            try:
                df = load_and_clean_data(uploaded_file)
                st.sidebar.success(f"Loaded {len(df):,} records")
            except ValueError as e:
                st.sidebar.error(str(e))
                df = None

    if df is None:
        st.info("Upload a CSV or Excel file to see the dashboard.")
        st.stop()

    # Filter controls
    st.sidebar.header("Filters")

    min_date = df["Order_Date"].min().date()
    max_date = df["Order_Date"].max().date()

    start_date, end_date = st.sidebar.date_input(
        "Date Range",
        value=(min_date, max_date),
        min_value=min_date,
        max_value=max_date,
    )

    # date_input can return a single date or tuple; normalize
    if isinstance(start_date, tuple):
        # streamlit older versions; keep safe
        start_date, end_date = start_date

    categories = st.sidebar.multiselect(
        "Product Category",
        options=sorted(df["Category"].unique()),
        default=sorted(df["Category"].unique()),
    )

    regions = st.sidebar.multiselect(
        "Region",
        options=sorted(df["Region"].unique()),
        default=sorted(df["Region"].unique()),
    )

    product = st.sidebar.selectbox(
        "Product Name",
        options=["All"] + sorted(df["Product"].unique()),
        index=0,
    )

    filtered = filter_data(df, start_date, end_date, categories, regions, product)

    if filtered.empty:
        st.warning("No data matches the selected filters.")
        st.stop()

    # KPIs
    metrics = kpi_metrics(filtered)

    col1, col2, col3, col4 = st.columns(4, gap="medium")

    def kpi_card(label, value, formatter):
        fig = go.Figure()
        fig.add_trace(go.Indicator(mode="number", value=formatter(value)))
        fig.update_layout(
            template=None,
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)",
            margin=dict(l=0, r=0, t=0, b=0),
            height=100,
        )
        return fig

    col1.metric("Total Sales", format_currency(metrics["Total Sales"]))
    col2.metric("Total Revenue", format_currency(metrics["Total Revenue"]))
    col3.metric("Total Orders", format_int(metrics["Total Orders"]))
    col4.metric("Avg Order Value", format_currency(metrics["Average Order Value"]))

    st.divider()

    # Charts layout
    c1, c2 = st.columns(2)
    with c1:
        st.plotly_chart(monthly_revenue_trend(filtered), use_container_width=True)
    with c2:
        st.plotly_chart(sales_by_category(filtered), use_container_width=True)

    c3, c4 = st.columns(2)
    with c3:
        st.plotly_chart(top_10_products_by_revenue(filtered), use_container_width=True)
    with c4:
        st.plotly_chart(revenue_distribution_by_region(filtered), use_container_width=True)

    st.plotly_chart(revenue_vs_quantity(filtered), use_container_width=True)

    # Data preview (optional, helpful for internship)
    with st.expander("Show filtered data preview", expanded=False):
        st.dataframe(filtered.head(200), use_container_width=True)


if __name__ == "__main__":
    main()

