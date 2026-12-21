
-- ============================================================
-- BLUESTOCK MUTUAL FUND ANALYTICS
-- 10 ANALYTICAL SQL QUERIES
-- ============================================================


-- Q1. TOP 5 FUNDS BY AUM

SELECT
    f.amfi_code,
    f.scheme_name,
    f.fund_house,
    p.aum_crore
FROM fact_performance p
JOIN dim_fund f
    ON p.fund_key = f.fund_key
ORDER BY p.aum_crore DESC
LIMIT 5;


-- Q2. AVERAGE NAV PER MONTH FOR EACH FUND

SELECT
    f.scheme_name,
    d.year,
    d.month,
    d.month_name,
    ROUND(AVG(n.nav), 4) AS average_monthly_nav
FROM fact_nav n
JOIN dim_fund f
    ON n.fund_key = f.fund_key
JOIN dim_date d
    ON n.date_key = d.date_key
GROUP BY
    f.fund_key,
    f.scheme_name,
    d.year,
    d.month,
    d.month_name
ORDER BY
    f.scheme_name,
    d.year,
    d.month;


-- Q3. SIP YEAR-ON-YEAR GROWTH

SELECT
    d.full_date AS month,
    s.sip_inflow_crore,
    s.yoy_growth_pct
FROM fact_sip_inflows s
JOIN dim_date d
    ON s.date_key = d.date_key
WHERE s.yoy_growth_pct IS NOT NULL
ORDER BY d.full_date;


-- Q4. TRANSACTIONS BY STATE

SELECT
    state,
    COUNT(*) AS total_transactions,
    SUM(amount_inr) AS total_transaction_amount,
    ROUND(AVG(amount_inr), 2) AS average_transaction_amount
FROM fact_transactions
GROUP BY state
ORDER BY total_transaction_amount DESC;


-- Q5. FUNDS WITH EXPENSE RATIO BELOW 1%

SELECT
    amfi_code,
    scheme_name,
    fund_house,
    category,
    plan,
    expense_ratio_pct
FROM dim_fund
WHERE expense_ratio_pct < 1
ORDER BY expense_ratio_pct ASC;


-- Q6. TOP 10 FUNDS BY THREE-YEAR RETURN

SELECT
    f.scheme_name,
    f.fund_house,
    f.category,
    p.return_3yr_pct,
    p.sharpe_ratio,
    p.sortino_ratio
FROM fact_performance p
JOIN dim_fund f
    ON p.fund_key = f.fund_key
ORDER BY p.return_3yr_pct DESC
LIMIT 10;


-- Q7. LATEST AUM BY FUND HOUSE

SELECT
    a.fund_house,
    d.full_date AS reporting_date,
    a.aum_crore,
    a.num_schemes
FROM fact_aum a
JOIN dim_date d
    ON a.date_key = d.date_key
WHERE a.date_key = (
    SELECT MAX(date_key)
    FROM fact_aum
)
ORDER BY a.aum_crore DESC;


-- Q8. CATEGORY-WISE TOTAL NET INFLOWS

SELECT
    category,
    ROUND(SUM(net_inflow_crore), 2) AS total_net_inflow_crore
FROM fact_category_inflows
GROUP BY category
ORDER BY total_net_inflow_crore DESC;


-- Q9. PORTFOLIO SECTOR EXPOSURE

SELECT
    sector,
    COUNT(*) AS holding_records,
    ROUND(SUM(market_value_cr), 2) AS total_market_value_cr
FROM fact_portfolio_holdings
GROUP BY sector
ORDER BY total_market_value_cr DESC;


-- Q10. BENCHMARK DAILY RETURN SUMMARY

WITH daily_returns AS (
    SELECT
        b.index_name,
        d.full_date,
        b.close_value,
        LAG(b.close_value) OVER (
            PARTITION BY b.index_name
            ORDER BY d.full_date
        ) AS previous_close
    FROM fact_benchmark_indices b
    JOIN dim_date d
        ON b.date_key = d.date_key
),
calculated_returns AS (
    SELECT
        index_name,
        full_date,
        ((close_value / previous_close) - 1) * 100
            AS daily_return_pct
    FROM daily_returns
    WHERE previous_close IS NOT NULL
      AND previous_close > 0
)
SELECT
    index_name,
    COUNT(*) AS observations,
    ROUND(AVG(daily_return_pct), 4) AS average_daily_return_pct,
    ROUND(MAX(daily_return_pct), 4) AS maximum_daily_return_pct,
    ROUND(MIN(daily_return_pct), 4) AS minimum_daily_return_pct
FROM calculated_returns
GROUP BY index_name
ORDER BY average_daily_return_pct DESC;
