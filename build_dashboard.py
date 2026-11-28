#!/usr/bin/env python3
"""
Telco Customer Churn - interactive dashboard (Power BI-style single-page report).
Personal data-analysis project.
Source: IBM Telco Customer Churn sample dataset (7,043 customers).

Builds: churn.db (SQLite), dashboard.html (self-contained), and prints key metrics.
"""
import json
import sqlite3
from pathlib import Path

import pandas as pd
import plotly.graph_objects as go
import plotly.io as pio

BASE = Path(__file__).resolve().parent
CSV = BASE / "telco_customer_churn.csv"

BLUE = "#2f5597"; RED = "#c00000"; TEAL = "#2e9e97"; GREY = "#8496b0"; BG = "#f4f6fa"


def load():
    df = pd.read_csv(CSV)
    df["TotalCharges"] = pd.to_numeric(df["TotalCharges"], errors="coerce")
    df["churn_flag"] = (df["Churn"] == "Yes").astype(int)
    return df


def build_db(df):
    db = BASE / "churn.db"
    if db.exists():
        db.unlink()
    con = sqlite3.connect(db)
    df.drop(columns=["churn_flag"]).to_sql("customers", con, index=False)
    con.close()


def churn_rate_by(df, col):
    g = df.groupby(col)["churn_flag"].agg(["mean", "count"]).reset_index()
    g["mean"] = (g["mean"] * 100).round(1)
    return g.sort_values("mean", ascending=True)


def bar(df_col, title, color):
    return go.Figure(go.Bar(x=df_col["mean"], y=df_col[df_col.columns[0]], orientation="h",
                            marker_color=color, text=df_col["mean"].astype(str) + "%", textposition="outside")) \
        .update_layout(title=title, template="plotly_white", height=320, margin=dict(l=10, r=40, t=50, b=10),
                       xaxis_title="Churn rate (%)", yaxis_title="")


def main():
    df = load()
    build_db(df)
    n = len(df)
    churned = int(df["churn_flag"].sum())
    rate = round(100 * churned / n, 1)
    avg_monthly = round(df["MonthlyCharges"].mean(), 2)
    avg_tenure = round(df["tenure"].mean(), 1)
    revenue_at_risk = round(df.loc[df["churn_flag"] == 1, "MonthlyCharges"].sum(), 0)

    figs = {}
    figs["contract"] = bar(churn_rate_by(df, "Contract"), "Churn rate by contract type", BLUE)
    figs["internet"] = bar(churn_rate_by(df, "InternetService"), "Churn rate by internet service", TEAL)
    figs["payment"] = bar(churn_rate_by(df, "PaymentMethod"), "Churn rate by payment method", GREY)

    t = df.groupby("Partner")["churn_flag"].mean()  # placeholder no-op to keep structure clear
    dep = churn_rate_by(df, "Dependents")
    figs["dependents"] = bar(dep, "Churn rate by dependents", TEAL)

    tenure = df.copy()
    tenure["tenure_band"] = pd.cut(tenure["tenure"], bins=[-1, 6, 12, 24, 48, 72],
                                   labels=["0-6 mo", "7-12 mo", "1-2 yr", "2-4 yr", "4-6 yr"])
    figs["tenure"] = bar(churn_rate_by(tenure, "tenure_band"), "Churn rate by tenure band", RED)
    figs["tenure"].update_xaxes(autorange="reversed")  # keep band order logical in h-bar

    hist = go.Figure()
    hist.add_histogram(x=df.loc[df["churn_flag"] == 0, "MonthlyCharges"], name="Stayed", marker_color=BLUE, opacity=0.75, nbinsx=40)
    hist.add_histogram(x=df.loc[df["churn_flag"] == 1, "MonthlyCharges"], name="Churned", marker_color=RED, opacity=0.75, nbinsx=40)
    hist.update_layout(title="Monthly charges distribution", template="plotly_white", barmode="overlay",
                       height=320, margin=dict(l=10, r=10, t=50, b=10), xaxis_title="Monthly charges (USD)", yaxis_title="Customers",
                       legend=dict(orientation="h", y=1.12))
    figs["charges"] = hist

    divs = {k: pio.to_html(f, full_html=False, include_plotlyjs=("inline" if k == "contract" else False),
                           config={"displayModeBar": False}) for k, f in figs.items()}

    kpis = [
        ("Customers", f"{n:,}"),
        ("Overall churn rate", f"{rate}%"),
        ("Avg monthly charges", f"${avg_monthly:,.2f}"),
        ("Avg tenure", f"{avg_tenure} months"),
        ("Monthly revenue at risk", f"${revenue_at_risk:,.0f}"),
    ]
    kpi_html = "".join(
        f'<div class="kpi"><div class="kpi-v">{v}</div><div class="kpi-l">{k}</div></div>' for k, v in kpis)

    def card(div):
        return f'<div class="card">{div}</div>'

    html = f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Telco Customer Churn Dashboard</title>
<style>
 body {{ margin:0; font-family:'Segoe UI',Arial,sans-serif; background:{BG}; color:#1f2d3d; }}
 header {{ background:{BLUE}; color:#fff; padding:22px 32px; }}
 header h1 {{ margin:0; font-size:24px; }}
 header p {{ margin:6px 0 0; opacity:.85; font-size:13px; }}
 .kpis {{ display:flex; gap:16px; padding:20px 32px 0; flex-wrap:wrap; }}
 .kpi {{ background:#fff; border-radius:10px; padding:16px 22px; box-shadow:0 1px 3px rgba(0,0,0,.08); flex:1; min-width:150px; }}
 .kpi-v {{ font-size:26px; font-weight:700; color:{BLUE}; }}
 .kpi-l {{ font-size:12px; color:#5b6b7f; margin-top:4px; text-transform:uppercase; letter-spacing:.4px; }}
 .grid {{ display:grid; grid-template-columns:repeat(auto-fit,minmax(420px,1fr)); gap:16px; padding:20px 32px 32px; }}
 .card {{ background:#fff; border-radius:10px; padding:10px 14px; box-shadow:0 1px 3px rgba(0,0,0,.08); }}
 footer {{ padding:0 32px 28px; font-size:12px; color:#5b6b7f; }}
</style></head><body>
<header><h1>Telco Customer Churn Dashboard</h1>
<p>Personal data-analysis project &middot; IBM Telco Customer Churn sample dataset (7,043 customers) &middot; built with Python, SQL and Plotly</p></header>
<div class="kpis">{kpi_html}</div>
<div class="grid">
{card(divs['contract'])}
{card(divs['internet'])}
{card(divs['payment'])}
{card(divs['tenure'])}
{card(divs['dependents'])}
{card(divs['charges'])}
</div>
<footer>Source: IBM Telco Customer Churn sample dataset (public). Dashboard generated by build_dashboard.py.</footer>
</body></html>"""
    (BASE / "dashboard.html").write_text(html)

    # Key metrics for the README / preview
    def rate_of(mask):
        return round(100 * df.loc[mask, "churn_flag"].mean(), 1)
    metrics = {
        "customers": n, "churned": churned, "churn_rate_pct": rate,
        "avg_monthly_charges_usd": avg_monthly, "avg_tenure_months": avg_tenure,
        "monthly_revenue_at_risk_usd": revenue_at_risk,
        "churn_month_to_month_pct": rate_of(df["Contract"] == "Month-to-month"),
        "churn_two_year_pct": rate_of(df["Contract"] == "Two year"),
        "churn_fiber_pct": rate_of(df["InternetService"] == "Fiber optic"),
        "churn_dsl_pct": rate_of(df["InternetService"] == "DSL"),
        "churn_electronic_check_pct": rate_of(df["PaymentMethod"] == "Electronic check"),
        "churn_senior_pct": rate_of(df["SeniorCitizen"] == 1),
        "churn_non_senior_pct": rate_of(df["SeniorCitizen"] == 0),
        "churn_no_tech_support_pct": rate_of(df["TechSupport"] == "No"),
        "churn_tech_support_pct": rate_of(df["TechSupport"] == "Yes"),
        "churn_first_6mo_pct": rate_of(df["tenure"] <= 6),
        "churn_over_4yr_pct": rate_of(df["tenure"] > 48),
    }
    print(json.dumps(metrics, indent=2))


if __name__ == "__main__":
    main()
