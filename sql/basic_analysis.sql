-- ============================================================================
-- SQL ANALYSIS PART 1: CORE BUSINESS KPI METRICS
-- Queries 1 to 4: Aggregate Volume, Value, Highest Systems & Benchmarks
-- ============================================================================

-- ----------------------------------------------------------------------------
-- BUSINESS QUESTION 1:
-- What is the total UPI transaction volume (cumulative and by calendar year)?
-- ----------------------------------------------------------------------------
-- Overall Cumulative UPI Volume
SELECT 
    'All Time (Jan 2020 - Oct 2026)' AS period,
    COUNT(*) AS total_months,
    ROUND(SUM(volume_mn), 2) AS total_volume_mn,
    ROUND(SUM(volume_mn) / 1000.0, 2) AS total_volume_billions,
    ROUND(AVG(volume_mn), 2) AS monthly_avg_volume_mn,
    ROUND(MIN(volume_mn), 2) AS min_monthly_volume_mn,
    ROUND(MAX(volume_mn), 2) AS max_monthly_volume_mn
FROM fact_digital_payments_monthly
WHERE payment_system = 'UPI';

-- Annual Breakdown of UPI Volume
SELECT 
    year,
    COUNT(*) AS months_reported,
    ROUND(SUM(volume_mn), 2) AS annual_volume_mn,
    ROUND(SUM(volume_mn) / 1000.0, 2) AS annual_volume_billions,
    ROUND(AVG(volume_mn), 2) AS monthly_avg_volume_mn
FROM fact_digital_payments_monthly
WHERE payment_system = 'UPI'
GROUP BY year
ORDER BY year ASC;

-- ----------------------------------------------------------------------------
-- BUSINESS QUESTION 2:
-- What is the total UPI transaction value (cumulative and by calendar year)?
-- ----------------------------------------------------------------------------
-- Overall Cumulative UPI Value
SELECT 
    'All Time (Jan 2020 - Oct 2026)' AS period,
    ROUND(SUM(value_cr), 2) AS total_value_cr,
    ROUND(SUM(value_cr) / 100000.0, 2) AS total_value_lakh_crores,
    ROUND(AVG(value_cr), 2) AS monthly_avg_value_cr,
    ROUND(AVG(average_transaction_value_inr), 2) AS overall_avg_ticket_size_inr
FROM fact_digital_payments_monthly
WHERE payment_system = 'UPI';

-- Annual Breakdown of UPI Value
SELECT 
    year,
    COUNT(*) AS months_reported,
    ROUND(SUM(value_cr), 2) AS annual_value_cr,
    ROUND(SUM(value_cr) / 100000.0, 2) AS annual_value_lakh_crores,
    ROUND(AVG(average_transaction_value_inr), 2) AS avg_ticket_size_inr
FROM fact_digital_payments_monthly
WHERE payment_system = 'UPI'
GROUP BY year
ORDER BY year ASC;

-- ----------------------------------------------------------------------------
-- BUSINESS QUESTION 3:
-- Which payment system has the highest transaction volume?
-- ----------------------------------------------------------------------------
WITH system_volume_summary AS (
    SELECT 
        payment_system,
        ROUND(SUM(volume_mn), 2) AS total_volume_mn,
        ROUND(SUM(volume_mn) / 1000.0, 2) AS total_volume_billions,
        ROUND(AVG(volume_mn), 2) AS avg_monthly_volume_mn,
        ROUND((SUM(volume_mn) / SUM(SUM(volume_mn)) OVER ()) * 100.0, 2) AS volume_share_overall_pct
    FROM fact_digital_payments_monthly
    GROUP BY payment_system
)
SELECT 
    payment_system,
    total_volume_mn,
    total_volume_billions,
    avg_monthly_volume_mn,
    volume_share_overall_pct,
    DENSE_RANK() OVER (ORDER BY total_volume_mn DESC) AS volume_rank
FROM system_volume_summary
ORDER BY volume_rank ASC;

-- ----------------------------------------------------------------------------
-- BUSINESS QUESTION 4:
-- Which payment system has the highest transaction value?
-- ----------------------------------------------------------------------------
WITH system_value_summary AS (
    SELECT 
        payment_system,
        ROUND(SUM(value_cr), 2) AS total_value_cr,
        ROUND(SUM(value_cr) / 100000.0, 2) AS total_value_lakh_crores,
        ROUND(AVG(value_cr), 2) AS avg_monthly_value_cr,
        ROUND(AVG(average_transaction_value_inr), 2) AS avg_ticket_size_inr,
        ROUND((SUM(value_cr) / SUM(SUM(value_cr)) OVER ()) * 100.0, 2) AS value_share_overall_pct
    FROM fact_digital_payments_monthly
    GROUP BY payment_system
)
SELECT 
    payment_system,
    total_value_cr,
    total_value_lakh_crores,
    avg_monthly_value_cr,
    avg_ticket_size_inr,
    value_share_overall_pct,
    DENSE_RANK() OVER (ORDER BY total_value_cr DESC) AS value_rank
FROM system_value_summary
ORDER BY value_rank ASC;
