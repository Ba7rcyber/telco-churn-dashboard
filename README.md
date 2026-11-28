# Telco Customer Churn Dashboard

Personal data-analysis project. An interactive, Power BI-style single-page dashboard on the IBM Telco Customer Churn sample dataset (7,043 customers), built with Python (pandas, Plotly) and SQL (SQLite).

This is a learning project built on a real public dataset. Every figure is computed from the data; nothing is estimated or invented.

## Dataset

- Source: IBM Telco Customer Churn sample dataset (public), mirrored at https://github.com/IBM/telco-customer-churn-on-icp4d
- The raw CSV is included in this repo as `telco_customer_churn.csv` (7,043 rows, 21 columns: demographics, services, contract, billing, churn label)

## The dashboard

`dashboard.html` is a self-contained interactive report (no server needed - open it in any browser). It has five KPI cards and six interactive charts:

- KPI cards: customers, overall churn rate, average monthly charges, average tenure, monthly revenue at risk
- Churn rate by contract type
- Churn rate by internet service
- Churn rate by payment method
- Churn rate by tenure band
- Churn rate by dependents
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
- `build_dashboard.py` - reproducible build: parses the CSV, rebuilds `churn.db`, regenerates `dashboard.html` and prints all metrics
- `queries.sql` - the SQL behind the KPIs and charts (7 queries against `churn.db`)
- `telco_customer_churn.csv` - raw dataset
- `dashboard_charts_check.png` - static render of the main charts
- Note: `churn.db` is generated locally by `build_dashboard.py` and intentionally not committed

## Reproduce

```bash
pip install pandas plotly
python3 build_dashboard.py   # rebuilds churn.db and dashboard.html, prints key metrics
```

## Tools

Python (pandas, Plotly) - SQL (SQLite) - HTML/CSS
