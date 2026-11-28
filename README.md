# Telco Customer Churn Dashboard

Personal data-analysis project. An interactive, Power BI-style single-page dashboard on the IBM Telco Customer Churn sample dataset (7,043 customers), built with Python (pandas, Plotly) and SQL (SQLite).

This is a learning project built on a real public dataset. Every figure is computed from the data; nothing is estimated or invented.

## Dataset

- Source: IBM Telco Customer Churn sample dataset (public), mirrored at https://github.com/IBM/telco-customer-churn-on-icp4d
- The raw CSV is included in this repo as `telco_customer_churn.csv` (7,043 rows, 21 columns: demographics, services, contract, billing, churn label)

## Live demo

https://ba7rcyber.github.io/telco-churn-dashboard/dashboard.html (hosted with GitHub Pages)

## The dashboard

`dashboard.html` is a self-contained, Power BI-style interactive report (no server needed - open it in any browser). The whole dataset is embedded in the page, and a filter pane with slicers - contract, internet service, payment method, senior citizen and a tenure range - recomputes every KPI card and chart live in the browser:

- KPI cards: customers, churn rate, monthly revenue at risk, average tenure
- Churn distribution donut
- Churn rate by tenure band
- Churn rate by contract type
- Churn rate by internet service
- Churn rate by payment method
- Churn rate by tech support
- Monthly charges distribution, churned vs retained

![Dashboard charts](dashboard_charts_check.png)

## Key findings

- Overall churn rate: 26.5% (1,869 of 7,043 customers).
- Contract length is the strongest signal: month-to-month customers churn at 42.7% vs 11.3% (one year) and 2.8% (two year).
- New customers are the leak: 52.9% churn within the first 6 months, vs 9.5% for customers past 4 years.
- Fiber optic customers churn at 41.9% vs 19.0% for DSL.
- Electronic check payers churn at 45.3%, roughly triple the rate of automatic payment methods (15-19%).
- Customers without tech support churn at 41.6% vs 15.2% with it.
- Senior citizens churn at 41.7% vs 23.6% for other customers.
- Monthly revenue at risk from current churners: $139,131.

## Repo contents

- `dashboard.html` - the interactive dashboard (self-contained, plotly.js embedded)
- `build_dashboard.py` - reproducible build: parses the CSV, rebuilds `churn.db` and prints all metrics
- `build_dashboard_v2.py` - generates the interactive `dashboard.html` (embeds plotly.js, the dataset and the slicer logic)
- `queries.sql` - the SQL behind the KPIs and charts (7 queries against `churn.db`)
- `telco_customer_churn.csv` - raw dataset
- `dashboard_charts_check.png` - static render of the main charts
- Note: `churn.db` is generated locally by `build_dashboard.py` and intentionally not committed

## Reproduce

```bash
pip install pandas plotly
python3 build_dashboard.py    # rebuilds churn.db, prints key metrics
python3 build_dashboard_v2.py # regenerates dashboard.html (needs the plotly bundle from an existing dashboard.html or plotly installed)
```

## Tools

Python (pandas, Plotly) - SQL (SQLite) - HTML/CSS
