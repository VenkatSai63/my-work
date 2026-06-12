# Sales & Revenue Analysis Dashboard (Streamlit)

## Project Overview
This project is a professional **Sales & Revenue Analysis Dashboard** built with **Python, Streamlit, Pandas, NumPy, and Plotly**. It enables users to upload a CSV/Excel dataset, automatically clean it, apply interactive filters, and explore key sales and revenue insights through KPI cards and interactive charts.

## Features
- Upload **CSV or Excel** files
- Automatic data loading and cleaning
- Validation with clear error messages for:
  - Invalid file formats
  - Missing required columns
  - Unparseable dates
- Interactive filters:
  - Date Range
  - Product Category
  - Region
  - Product Name
- KPI cards:
  - Total Sales (Revenue sum)
  - Total Revenue (same as total sales)
  - Total Orders (unique Order_ID)
  - Average Order Value (mean Revenue)
- Plotly visualizations:
  - Monthly Revenue Trend (Line)
  - Sales by Category (Bar) *(Revenue by Category)*
  - Top 10 Products by Revenue (Horizontal Bar)
  - Revenue Distribution by Region (Pie)
  - Revenue vs Quantity Sold (Scatter)
- Responsive layout optimized for dashboard viewing

## Installation Steps
1. Create a virtual environment (recommended):
   ```bash
   python -m venv venv
   ```
2. Activate it:
   - Windows (CMD):
     ```bash
     venv\Scripts\activate
     ```
3. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

## How to Run
From the project folder:
```bash
streamlit run app.py
```

## Screenshots
Add screenshots here (recommended 3–5):
- Dashboard landing view
- Filters and KPI updates
- Each chart visualization

> Example filenames:
> - `screenshots/dashboard-overview.png`
> - `screenshots/filters-kpis.png`
> - `screenshots/monthly-trend.png`

## Future Enhancements
- Add additional KPIs (e.g., gross margin, discount impact)
- Support multiple sheets selection for Excel
- Add “Download filtered data” button
- Add forecasting (e.g., simple time-series projection for revenue)
- Improve data quality checks (outlier detection, revenue consistency validation)
- Add role-based views for Business Analyst vs Data Analyst personas

## Dataset Requirements
The dashboard expects the dataset to include these columns:
- `Order_ID`
- `Order_Date`
- `Product`
- `Category`
- `Region`
- `Quantity`
- `Unit_Price`
- `Revenue`

> **Tip:** `Revenue` should represent the total revenue for the order line (typically `Quantity * Unit_Price`).

