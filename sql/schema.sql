-- ============================================================================
-- INDIA DIGITAL PAYMENTS INTELLIGENCE: POSTGRESQL RELATIONAL SCHEMA
-- Relational Star-Schema DDL for Digital Payment Transactions
-- ============================================================================

-- Drop existing tables/views if recreating
DROP VIEW IF EXISTS v_upi_monthly_performance CASCADE;
DROP VIEW IF EXISTS v_payment_system_market_share CASCADE;
DROP TABLE IF EXISTS fact_digital_payments_monthly CASCADE;
DROP TABLE IF EXISTS dim_date CASCADE;
DROP TABLE IF EXISTS dim_payment_system CASCADE;

-- ----------------------------------------------------------------------------
-- 1. DIMENSION TABLE: DIM_DATE
-- ----------------------------------------------------------------------------
CREATE TABLE dim_date (
    date_key INT PRIMARY KEY,                       -- YYYYMMDD integer surrogate key
    full_date DATE NOT NULL UNIQUE,                 -- YYYY-MM-01
    year INT NOT NULL,                              -- Calendar Year (2020 - 2026)
    month_num INT NOT NULL CHECK (month_num BETWEEN 1 AND 12),
    month_name VARCHAR(15) NOT NULL,                -- 'January', 'February', ...
    month_short VARCHAR(3) NOT NULL,                -- 'Jan', 'Feb', ...
    year_month VARCHAR(7) NOT NULL,                 -- '2024-10'
    calendar_quarter VARCHAR(2) NOT NULL,           -- 'Q1', 'Q2', 'Q3', 'Q4'
    calendar_year_quarter VARCHAR(7) NOT NULL,      -- '2024 Q4'
    fiscal_year VARCHAR(12) NOT NULL,               -- 'FY 2024-25' (Apr-Mar)
    fiscal_quarter VARCHAR(6) NOT NULL              -- 'FY-Q1', 'FY-Q2', ...
);

-- Index for temporal joins and partition slicing
CREATE INDEX idx_dim_date_year_month ON dim_date (year, month_num);
CREATE INDEX idx_dim_date_fiscal ON dim_date (fiscal_year, fiscal_quarter);

-- ----------------------------------------------------------------------------
-- 2. DIMENSION TABLE: DIM_PAYMENT_SYSTEM
-- ----------------------------------------------------------------------------
CREATE TABLE dim_payment_system (
    payment_system_id INT PRIMARY KEY,
    payment_system VARCHAR(20) NOT NULL UNIQUE,     -- 'UPI', 'IMPS', 'NEFT', 'RTGS'
    full_name VARCHAR(100) NOT NULL,
    category VARCHAR(50) NOT NULL,                  -- 'Retail Instant', 'Wholesale Large-Value'
    settlement_type VARCHAR(50) NOT NULL,
    operator VARCHAR(100) NOT NULL,                 -- 'NPCI', 'RBI'
    regulatory_authority VARCHAR(100) NOT NULL,     -- 'Reserve Bank of India (RBI)'
    primary_use_case VARCHAR(150) NOT NULL,
    typical_ticket_size_tier VARCHAR(50) NOT NULL
);

-- ----------------------------------------------------------------------------
-- 3. FACT TABLE: FACT_DIGITAL_PAYMENTS_MONTHLY
-- ----------------------------------------------------------------------------
CREATE TABLE fact_digital_payments_monthly (
    fact_id BIGSERIAL PRIMARY KEY,
    date DATE NOT NULL,
    year INT NOT NULL,
    month INT NOT NULL,
    month_name VARCHAR(3) NOT NULL,
    quarter VARCHAR(2) NOT NULL,
    financial_year VARCHAR(12) NOT NULL,
    financial_quarter VARCHAR(6) NOT NULL,
    payment_system VARCHAR(20) NOT NULL,
    volume_mn NUMERIC(15, 2) NOT NULL CHECK (volume_mn > 0),
    value_cr NUMERIC(15, 2) NOT NULL CHECK (value_cr > 0),
    average_transaction_value_inr NUMERIC(15, 2) NOT NULL CHECK (average_transaction_value_inr > 0),
    live_banks INT,                                 -- Applicable for UPI
    source VARCHAR(100) NOT NULL,
    reporting_frequency VARCHAR(20) NOT NULL DEFAULT 'Monthly',
    
    -- Foreign Key Relationships
    CONSTRAINT fk_payment_system FOREIGN KEY (payment_system) 
        REFERENCES dim_payment_system (payment_system) ON DELETE RESTRICT,
    CONSTRAINT fk_full_date FOREIGN KEY (date) 
        REFERENCES dim_date (full_date) ON DELETE RESTRICT,
        
    -- Unique constraint per period and payment infrastructure
    CONSTRAINT uq_date_system UNIQUE (date, payment_system)
);

CREATE INDEX idx_fact_date_system ON fact_digital_payments_monthly (date, payment_system);
CREATE INDEX idx_fact_system_year ON fact_digital_payments_monthly (payment_system, year);

-- ----------------------------------------------------------------------------
-- 4. ANALYTICAL VIEW: UPI MONTHLY PERFORMANCE
-- ----------------------------------------------------------------------------
CREATE VIEW v_upi_monthly_performance AS
SELECT 
    f.date,
    f.financial_year,
    f.financial_quarter,
    f.volume_mn,
    f.value_cr,
    f.average_transaction_value_inr,
    f.live_banks,
    -- Month-over-Month Growth
    ROUND(((f.volume_mn - LAG(f.volume_mn, 1) OVER (ORDER BY f.date)) / LAG(f.volume_mn, 1) OVER (ORDER BY f.date)) * 100.0, 2) AS mom_volume_growth_pct,
    ROUND(((f.value_cr - LAG(f.value_cr, 1) OVER (ORDER BY f.date)) / LAG(f.value_cr, 1) OVER (ORDER BY f.date)) * 100.0, 2) AS mom_value_growth_pct,
    -- Year-over-Year Growth (12 months lag)
    ROUND(((f.volume_mn - LAG(f.volume_mn, 12) OVER (ORDER BY f.date)) / LAG(f.volume_mn, 12) OVER (ORDER BY f.date)) * 100.0, 2) AS yoy_volume_growth_pct,
    ROUND(((f.value_cr - LAG(f.value_cr, 12) OVER (ORDER BY f.date)) / LAG(f.value_cr, 12) OVER (ORDER BY f.date)) * 100.0, 2) AS yoy_value_growth_pct,
    -- 3-Month Moving Average
    ROUND(AVG(f.volume_mn) OVER (ORDER BY f.date ROWS BETWEEN 2 PRECEDING AND CURRENT ROW), 2) AS rolling_3m_avg_volume_mn
FROM fact_digital_payments_monthly f
WHERE f.payment_system = 'UPI';

-- ----------------------------------------------------------------------------
-- 5. ANALYTICAL VIEW: MARKET SHARE DYNAMICS
-- ----------------------------------------------------------------------------
CREATE VIEW v_payment_system_market_share AS
SELECT 
    f.date,
    f.payment_system,
    f.volume_mn,
    f.value_cr,
    f.average_transaction_value_inr,
    ROUND((f.volume_mn / SUM(f.volume_mn) OVER (PARTITION BY f.date)) * 100.0, 2) AS volume_market_share_pct,
    ROUND((f.value_cr / SUM(f.value_cr) OVER (PARTITION BY f.date)) * 100.0, 2) AS value_market_share_pct
FROM fact_digital_payments_monthly f;
