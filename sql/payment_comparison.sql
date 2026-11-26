-- ============================================================================
-- SQL ANALYSIS PART 3: CROSS-PAYMENT SYSTEM COMPARISONS & MARKET SHARE MIX
-- Queries 10 to 13: Comparative Ratios, Market Share %, Payment Mix & CAGR
-- ============================================================================

-- ----------------------------------------------------------------------------
-- BUSINESS QUESTION 10:
-- How does UPI compare with IMPS and NEFT (Multi-System Benchmarking)?
-- ----------------------------------------------------------------------------
WITH recent_period AS (
    SELECT 
        date,
        payment_system,
        volume_mn,
        value_cr,
        average_transaction_value_inr
    FROM fact_digital_payments_monthly
    WHERE date = (SELECT MAX(date) FROM fact_digital_payments_monthly)
),
upi_benchmark AS (
    SELECT 
        volume_mn AS upi_volume,
        value_cr AS upi_value
    FROM recent_period
    WHERE payment_system = 'UPI'
)
SELECT 
    r.date,
    r.payment_system,
    r.volume_mn,
    r.value_cr,
    r.average_transaction_value_inr,
    ROUND(r.volume_mn / u.upi_volume, 4) AS volume_ratio_to_upi,
    ROUND(u.upi_volume / r.volume_mn, 2) AS upi_multiple_over_system,
    ROUND(r.value_cr / u.upi_value, 4) AS value_ratio_to_upi
FROM recent_period r
CROSS JOIN upi_benchmark u
ORDER BY r.volume_mn DESC;

-- ----------------------------------------------------------------------------
-- BUSINESS QUESTION 11:
-- What percentage of available digital payment volume is contributed by UPI?
-- ----------------------------------------------------------------------------
WITH monthly_shares AS (
    SELECT 
        date,
        year,
        payment_system,
        volume_mn,
        SUM(volume_mn) OVER (PARTITION BY date) AS total_ecosystem_volume_mn,
        ROUND((volume_mn / SUM(volume_mn) OVER (PARTITION BY date)) * 100.0, 2) AS volume_share_pct,
        value_cr,
        SUM(value_cr) OVER (PARTITION BY date) AS total_ecosystem_value_cr,
        ROUND((value_cr / SUM(value_cr) OVER (PARTITION BY date)) * 100.0, 2) AS value_share_pct
    FROM fact_digital_payments_monthly
)
SELECT 
    date,
    year,
    volume_mn AS upi_volume_mn,
    total_ecosystem_volume_mn,
    volume_share_pct AS upi_volume_share_pct,
    value_cr AS upi_value_cr,
    total_ecosystem_value_cr,
    value_share_pct AS upi_value_share_pct
FROM monthly_shares
WHERE payment_system = 'UPI'
ORDER BY date DESC
LIMIT 24;

-- ----------------------------------------------------------------------------
-- BUSINESS QUESTION 12:
-- How has the payment-system mix changed over time (Annual Mix Evolution)?
-- ----------------------------------------------------------------------------
WITH annual_system_totals AS (
    SELECT 
        year,
        payment_system,
        SUM(volume_mn) AS annual_volume_mn,
        SUM(value_cr) AS annual_value_cr
    FROM fact_digital_payments_monthly
    GROUP BY year, payment_system
),
annual_mix AS (
    SELECT 
        year,
        payment_system,
        ROUND(annual_volume_mn, 2) AS annual_volume_mn,
        ROUND((annual_volume_mn / SUM(annual_volume_mn) OVER (PARTITION BY year)) * 100.0, 2) AS volume_mix_pct,
        ROUND(annual_value_cr, 2) AS annual_value_cr,
        ROUND((annual_value_cr / SUM(annual_value_cr) OVER (PARTITION BY year)) * 100.0, 2) AS value_mix_pct
    FROM annual_system_totals
)
SELECT 
    year,
    payment_system,
    annual_volume_mn,
    volume_mix_pct,
    annual_value_cr,
    value_mix_pct
FROM annual_mix
ORDER BY year ASC, volume_mix_pct DESC;

-- ----------------------------------------------------------------------------
-- BUSINESS QUESTION 13:
-- Which payment system has the highest overall growth rate (CAGR & Multiple)?
-- ----------------------------------------------------------------------------
WITH start_end_points AS (
    SELECT 
        payment_system,
        MIN(date) AS start_date,
        MAX(date) AS end_date
    FROM fact_digital_payments_monthly
    GROUP BY payment_system
),
system_growth AS (
    SELECT 
        s.payment_system,
        v_start.volume_mn AS start_volume_mn,
        v_end.volume_mn AS end_volume_mn,
        ROUND(v_end.volume_mn / v_start.volume_mn, 2) AS volume_expansion_multiple,
        ROUND(((v_end.volume_mn - v_start.volume_mn) / v_start.volume_mn) * 100.0, 2) AS total_volume_growth_pct,
        v_start.value_cr AS start_value_cr,
        v_end.value_cr AS end_value_cr,
        ROUND(v_end.value_cr / v_start.value_cr, 2) AS value_expansion_multiple,
        ROUND(((v_end.value_cr - v_start.value_cr) / v_start.value_cr) * 100.0, 2) AS total_value_growth_pct
    FROM start_end_points s
    JOIN fact_digital_payments_monthly v_start 
        ON s.payment_system = v_start.payment_system AND s.start_date = v_start.date
    JOIN fact_digital_payments_monthly v_end 
        ON s.payment_system = v_end.payment_system AND s.end_date = v_end.date
)
SELECT 
    payment_system,
    start_volume_mn,
    end_volume_mn,
    volume_expansion_multiple,
    total_volume_growth_pct,
    start_value_cr,
    end_value_cr,
    value_expansion_multiple,
    total_value_growth_pct,
    DENSE_RANK() OVER (ORDER BY volume_expansion_multiple DESC) AS growth_rank_by_volume,
    DENSE_RANK() OVER (ORDER BY value_expansion_multiple DESC) AS growth_rank_by_value
FROM system_growth
ORDER BY growth_rank_by_volume ASC;
