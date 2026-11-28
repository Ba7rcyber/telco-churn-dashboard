-- Telco Customer Churn - SQL queries for churn.db (SQLite)
-- Table: customers (one row per customer, 21 columns from the IBM sample dataset)

-- 1. Overall churn rate
SELECT
  COUNT(*) AS customers,
  SUM(CASE WHEN Churn = 'Yes' THEN 1 ELSE 0 END) AS churned,
  ROUND(100.0 * SUM(CASE WHEN Churn = 'Yes' THEN 1 ELSE 0 END) / COUNT(*), 1) AS churn_rate_pct
FROM customers;

-- 2. Churn rate by contract type
SELECT
  Contract,
  COUNT(*) AS customers,
  ROUND(100.0 * SUM(CASE WHEN Churn = 'Yes' THEN 1 ELSE 0 END) / COUNT(*), 1) AS churn_rate_pct
FROM customers
GROUP BY Contract
ORDER BY churn_rate_pct DESC;

-- 3. Churn rate by internet service
SELECT
  InternetService,
  COUNT(*) AS customers,
  ROUND(100.0 * SUM(CASE WHEN Churn = 'Yes' THEN 1 ELSE 0 END) / COUNT(*), 1) AS churn_rate_pct
FROM customers
GROUP BY InternetService
ORDER BY churn_rate_pct DESC;

-- 4. Churn rate by tenure band
SELECT
  CASE
    WHEN tenure <= 6  THEN '0-6 mo'
    WHEN tenure <= 12 THEN '7-12 mo'
    WHEN tenure <= 24 THEN '1-2 yr'
    WHEN tenure <= 48 THEN '2-4 yr'
    ELSE '4-6 yr'
  END AS tenure_band,
  COUNT(*) AS customers,
  ROUND(100.0 * SUM(CASE WHEN Churn = 'Yes' THEN 1 ELSE 0 END) / COUNT(*), 1) AS churn_rate_pct
FROM customers
GROUP BY tenure_band
ORDER BY MIN(tenure);

-- 5. Support services and churn (tech support / online security)
SELECT
  TechSupport,
  COUNT(*) AS customers,
  ROUND(100.0 * SUM(CASE WHEN Churn = 'Yes' THEN 1 ELSE 0 END) / COUNT(*), 1) AS churn_rate_pct
FROM customers
GROUP BY TechSupport
ORDER BY churn_rate_pct DESC;

-- 6. Monthly revenue at risk from current churners vs retained
SELECT
  Churn,
  COUNT(*) AS customers,
  ROUND(SUM(MonthlyCharges), 0) AS monthly_revenue_usd,
  ROUND(AVG(MonthlyCharges), 2) AS avg_monthly_usd
FROM customers
GROUP BY Churn;

-- 7. Payment method churn ranking
SELECT
  PaymentMethod,
  COUNT(*) AS customers,
  ROUND(100.0 * SUM(CASE WHEN Churn = 'Yes' THEN 1 ELSE 0 END) / COUNT(*), 1) AS churn_rate_pct
FROM customers
GROUP BY PaymentMethod
ORDER BY churn_rate_pct DESC;
