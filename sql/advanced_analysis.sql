-- ============================================================================
-- SQL ANALYSIS PART 2: ADVANCED ANALYTICAL QUERIES & WINDOW FUNCTIONS
-- Queries 5 to 9, 14 & 15: MoM, YoY, Seasonality, Window Framing & Anomalies
-- ============================================================================

-- ----------------------------------------------------------------------------
-- BUSINESS QUESTION 5:
-- What is the monthly growth rate (MoM) of UPI across volume and value?
-- ----------------------------------------------------------------------------
WITH upi_monthly_lag AS (
    SELECT 
        date,
        year,
        month_name,
        volume_mn,
        value_cr,
        LAG(volume_mn, 1) OVER (ORDER BY date ASC) AS prev_month_volume,
        LAG(value_cr, 1) OVER (ORDER BY date ASC) AS prev_month_value
    FROM fact_digital_payments_monthly
    WHERE payment_system = 'UPI'
)
SELECT 
    date,
    year,
    month_name,
    volume_mn,
    prev_month_volume,
    ROUND(((volume_mn - prev_month_volume) / prev_month_volume) * 100.0, 2) AS mom_volume_growth_pct,
    value_cr,
    prev_month_value,
    ROUND(((value_cr - prev_month_value) / prev_month_value) * 100.0, 2) AS mom_value_growth_pct
FROM upi_monthly_lag
ORDER BY date DESC
LIMIT 24;

-- ----------------------------------------------------------------------------
-- BUSINESS QUESTION 6:
-- What is the Year-over-Year (YoY) growth rate of UPI?
-- ----------------------------------------------------------------------------
WITH upi_yoy_lag AS (
    SELECT 
        date,
        year,
        month_name,
        volume_mn,
        value_cr,
        LAG(volume_mn, 12) OVER (ORDER BY date ASC) AS prev_year_volume,
        LAG(value_cr, 12) OVER (ORDER BY date ASC) AS prev_year_value
    FROM fact_digital_payments_monthly
    WHERE payment_system = 'UPI'
)
SELECT 
    date,
    year,
    month_name,
    volume_mn,
    prev_year_volume,
    ROUND(((volume_mn - prev_year_volume) / prev_year_volume) * 100.0, 2) AS yoy_volume_growth_pct,
    value_cr,
    prev_year_value,
    ROUND(((value_cr - prev_year_value) / prev_year_value) * 100.0, 2) AS yoy_value_growth_pct
FROM upi_yoy_lag
WHERE prev_year_volume IS NOT NULL
ORDER BY date DESC
LIMIT 24;

-- ----------------------------------------------------------------------------
-- BUSINESS QUESTION 7:
-- What is the average transaction value (ATV / ticket size) trend?
-- ----------------------------------------------------------------------------
SELECT 
    year,
    ROUND(AVG(average_transaction_value_inr), 2) AS avg_annual_ticket_size_inr,
    ROUND(MIN(average_transaction_value_inr), 2) AS min_ticket_size_inr,
    ROUND(MAX(average_transaction_value_inr), 2) AS max_ticket_size_inr,
    ROUND(STDDEV(average_transaction_value_inr), 2) AS stddev_ticket_size_inr
FROM fact_digital_payments_monthly
WHERE payment_system = 'UPI'
GROUP BY year
ORDER BY year ASC;

-- ----------------------------------------------------------------------------
-- BUSINESS QUESTION 8:
-- Which months have the highest transaction activity (Seasonal Ranking)?
-- ----------------------------------------------------------------------------
WITH monthly_seasonality AS (
    SELECT 
        month,
        month_name,
        COUNT(DISTINCT year) AS sample_years,
        ROUND(AVG(volume_mn), 2) AS avg_volume_mn,
        ROUND(AVG(value_cr), 2) AS avg_value_cr,
        ROUND(AVG(average_transaction_value_inr), 2) AS avg_ticket_size_inr
    FROM fact_digital_payments_monthly
    WHERE payment_system = 'UPI'
    GROUP BY month, month_name
)
SELECT 
    month,
    month_name,
    avg_volume_mn,
    avg_value_cr,
    avg_ticket_size_inr,
    DENSE_RANK() OVER (ORDER BY avg_volume_mn DESC) AS volume_seasonality_rank,
    DENSE_RANK() OVER (ORDER BY avg_value_cr DESC) AS value_seasonality_rank
FROM monthly_seasonality
ORDER BY volume_seasonality_rank ASC;

-- ----------------------------------------------------------------------------
-- BUSINESS QUESTION 9:
-- What are the quarterly growth trends across Financial Quarters?
-- ----------------------------------------------------------------------------
WITH quarterly_aggregates AS (
    SELECT 
        financial_year,
        financial_quarter,
        MIN(date) AS quarter_start_date,
        ROUND(SUM(volume_mn), 2) AS quarterly_volume_mn,
        ROUND(SUM(value_cr), 2) AS quarterly_value_cr
    FROM fact_digital_payments_monthly
    WHERE payment_system = 'UPI'
    GROUP BY financial_year, financial_quarter
),
quarterly_growth AS (
    SELECT 
        financial_year,
        financial_quarter,
        quarter_start_date,
        quarterly_volume_mn,
        LAG(quarterly_volume_mn, 1) OVER (ORDER BY quarter_start_date ASC) AS prev_quarter_volume,
        quarterly_value_cr,
        LAG(quarterly_value_cr, 1) OVER (ORDER BY quarter_start_date ASC) AS prev_quarter_value
    FROM quarterly_aggregates
)
SELECT 
    financial_year,
    financial_quarter,
    quarterly_volume_mn,
    ROUND(((quarterly_volume_mn - prev_quarter_volume) / prev_quarter_volume) * 100.0, 2) AS qoq_volume_growth_pct,
    quarterly_value_cr,
    ROUND(((quarterly_value_cr - prev_quarter_value) / prev_quarter_value) * 100.0, 2) AS qoq_value_growth_pct
FROM quarterly_growth
ORDER BY quarter_start_date DESC
LIMIT 12;

-- ----------------------------------------------------------------------------
-- BUSINESS QUESTION 14:
-- What are the long-term transaction trends and 3M / 12M moving averages?
-- ----------------------------------------------------------------------------
SELECT 
    date,
    payment_system,
    volume_mn,
    ROUND(AVG(volume_mn) OVER (PARTITION BY payment_system ORDER BY date ROWS BETWEEN 2 PRECEDING AND CURRENT ROW), 2) AS moving_avg_3m_volume_mn,
    ROUND(AVG(volume_mn) OVER (PARTITION BY payment_system ORDER BY date ROWS BETWEEN 11 PRECEDING AND CURRENT ROW), 2) AS moving_avg_12m_volume_mn,
    value_cr,
    ROUND(AVG(value_cr) OVER (PARTITION BY payment_system ORDER BY date ROWS BETWEEN 2 PRECEDING AND CURRENT ROW), 2) AS moving_avg_3m_value_cr,
    ROUND(AVG(value_cr) OVER (PARTITION BY payment_system ORDER BY date ROWS BETWEEN 11 PRECEDING AND CURRENT ROW), 2) AS moving_avg_12m_value_cr
FROM fact_digital_payments_monthly
WHERE payment_system = 'UPI'
ORDER BY date DESC
LIMIT 24;

-- ----------------------------------------------------------------------------
-- BUSINESS QUESTION 15:
-- Which periods show unusual growth or decline (Anomaly Detection)?
-- ----------------------------------------------------------------------------
WITH monthly_diffs AS (
    SELECT 
        date,
        payment_system,
        volume_mn,
        value_cr,
        ROUND(((volume_mn - LAG(volume_mn, 1) OVER (PARTITION BY payment_system ORDER BY date)) / 
                LAG(volume_mn, 1) OVER (PARTITION BY payment_system ORDER BY date)) * 100.0, 2) AS mom_vol_change_pct,
        ROUND(((value_cr - LAG(value_cr, 1) OVER (PARTITION BY payment_system ORDER BY date)) / 
                LAG(value_cr, 1) OVER (PARTITION BY payment_system ORDER BY date)) * 100.0, 2) AS mom_val_change_pct
    FROM fact_digital_payments_monthly
)
SELECT 
    date,
    payment_system,
    volume_mn,
    mom_vol_change_pct,
    value_cr,
    mom_val_change_pct,
    CASE 
        WHEN mom_vol_change_pct <= -15.0 THEN 'Critical Contraction Shock (e.g. COVID Lockdown)'
        WHEN mom_vol_change_pct >= 20.0 THEN 'High Acceleration Surge (e.g. Festive Surge)'
        WHEN mom_vol_change_pct BETWEEN -15.0 AND -5.0 THEN 'Moderate Contraction (Calendar Days / Normalization)'
        ELSE 'Normal Fluctuation'
    END AS anomaly_classification
FROM monthly_diffs
WHERE ABS(mom_vol_change_pct) >= 10.0
ORDER BY date ASC;
