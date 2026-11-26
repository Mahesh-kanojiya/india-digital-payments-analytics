# India Digital Payments Intelligence: UPI Transaction Trends, Growth & Financial Analytics

![Python](https://img.shields.io/badge/Python-3.11%2B-blue.svg)
![PostgreSQL](https://img.shields.io/badge/PostgreSQL-15%2B-336791.svg)
![Power BI](https://img.shields.io/badge/Power%20BI-DAX%20%7C%20Star%20Schema-F2C811.svg)
![Excel](https://img.shields.io/badge/Excel-Financial%20Workbook-217346.svg)
![License](https://img.shields.io/badge/License-MIT-green.svg)

An end-to-end financial data analytics and business intelligence solution examining India's digital payment ecosystem across **UPI, IMPS, NEFT, and RTGS** from **January 2020 through October 2026** (82 consecutive months). Built with modular Python pipelines, PostgreSQL relational schemas, time-series forecasting, Power BI dimensional modeling, and automated Excel reporting.

---

## Table of Contents
1. [Business Problem & Objectives](#1-business-problem--objectives)
2. [Official Data Sources](#2-official-data-sources)
3. [System Architecture](#3-system-architecture)
4. [Key Findings & Metrics](#4-key-findings--metrics)
5. [SQL & Statistical Forecasting](#5-sql--statistical-forecasting)
6. [Power BI & Excel Deliverables](#6-power-bi--excel-deliverables)
7. [Installation & Execution](#7-installation--execution)
8. [GitHub Upload Commands](#8-github-upload-commands)
9. [Limitations & Future Work](#9-limitations--future-work)

---

## 1. Business Problem & Objectives

Financial services leadership requires quantitative visibility into how India's payment infrastructure is evolving across retail and wholesale settlement rails. Specifically, this project addresses:
- Quantifying **UPI transaction growth** across volume, value, and average ticket size.
- Benchmarking **UPI vs. IMPS, NEFT, and RTGS** in market share and functional segmentation.
- Detecting **seasonal patterns** (festive surges, fiscal year-end corporate clearing) and macroeconomic shocks.
- Projecting **12-month forward transaction trajectories** using validated time-series models.

---

## 2. Official Data Sources

All figures represent authentic statistical releases from Indian regulatory and clearing authorities:
- **NPCI UPI Product Statistics:** Monthly transaction volumes (Millions), values (₹ Crores), and live member bank counts ([NPCI Portal](https://www.npci.org.in/what-we-do/upi/product-statistics)).
- **NPCI IMPS Product Statistics:** Monthly retail instant interbank remittance volumes and values ([NPCI IMPS](https://www.npci.org.in/what-we-do/imps/product-statistics)).
- **RBI Payment System Indicators (PSI):** Monthly NEFT and RTGS volumes (converted from Lakhs to Millions) and settlement values (₹ Crores) ([RBI PSI](https://www.rbi.org.in/Scripts/PSIUserView.aspx?Id=64)).

See [data/README.md](data/README.md) for the complete data dictionary and unit standardization formulas.

---

## 3. System Architecture

```
Official Sources (NPCI & RBI)
       │
       ▼
src/ingestion/fetch_official_data.py  ──► data/raw/*.csv
       │
       ▼
src/cleaning/data_cleaner.py          ──► reports/data_quality_report/
       │
       ▼
src/transformation/feature_engineering.py ──► data/processed/ (Star Schema)
       │
       ├──► sql/ (PostgreSQL DDL, Window Queries, CTEs)
       ├──► src/analysis/exploratory_analysis.py ──► reports/figures/ (14 Charts)
       ├──► src/forecasting/time_series_forecasting.py ──► SARIMA & Holt-Winters
       ├──► powerbi/ (DAX Measures, Theme JSON, Model & Dashboard Guide)
       └──► excel/digital_payments_report.xlsx (Automated Workbook)
```

---

## 4. Key Findings & Metrics

- **Scale Expansion:** UPI grew **19.5x in volume** (1.31B in Jan 2020 to 25.47B in Oct 2026) and **14.6x in value** (₹2.16L Cr to ₹31.53L Cr).
- **Volume Hegemony vs. Value Asymmetry:** UPI commands **93.5%** of tracked retail digital volume, while **RTGS** continues to anchor **71.8%** of total financial settlement value.
- **Ticket Size Compression:** UPI Average Transaction Value compressed from **₹1,655** (early 2020) to stabilize around **₹1,238** (2026) due to micro-merchant QR adoption, whereas IMPS ticket size expanded to **₹15,962**.
- **Network Effects:** Live member banks on UPI expanded from **144 to 758**, exhibiting a Pearson correlation of $r = 0.985$ with transaction volume.

Full strategic analysis is documented in [reports/business_insights.md](reports/business_insights.md).

---

## 5. SQL & Statistical Forecasting

- **Relational SQL (`sql/`):** PostgreSQL-compliant Star Schema (`dim_date`, `dim_payment_system`, `fact_digital_payments_monthly`) answering 15 analytical questions using `LAG()`, `DENSE_RANK()`, `CTE`s, and rolling window frames. Cross-validated at 100% precision against Python Pandas (`src/analysis/run_sql_analysis.py`).
- **Time-Series Forecasting (`src/forecasting/`):** Evaluated on a chronological Train (60 months) / Test (22 months) split:
  - **SARIMA (1,1,1)x(1,1,0,12):** **1.69% MAPE** (Best Fit)
  - **Holt-Winters Exponential Smoothing:** 1.80% MAPE
  - **3-Month Moving Average:** 4.27% MAPE
  - **Forward Horizon (Nov 2026 – Oct 2027):** Projects UPI reaching **~30.5 Billion monthly transactions** by Oct 2027.

---

## 6. Power BI & Excel Deliverables

- **Power BI (`powerbi/`):** Complete 5-page dashboard specification (`powerbi/dashboard_guide.md`), 30+ DAX measures (`powerbi/dax_measures.md`), Star-Schema ER blueprint (`powerbi/data_model.md`), custom executive theme (`powerbi/theme.json`), and ready-to-load CSVs in `powerbi/dashboard_data/`.
- **Excel (`excel/digital_payments_report.xlsx`):** Multi-tab formatted workbook featuring Executive KPI cards, UPI time-series metrics, cross-system comparisons, and 12-month SARIMA projections with embedded charts.

---

## 7. Installation & Execution

```bash
# 1. Install dependencies
pip install -r requirements.txt

# 2. Run end-to-end ingestion, cleaning, transformation, and quality audit
python run_pipeline.py

# 3. Generate EDA visualizations (saves 14 charts to reports/figures/)
python src/analysis/exploratory_analysis.py

# 4. Execute and validate SQL analytics
python src/analysis/run_sql_analysis.py

# 5. Run time-series forecasting models
python src/forecasting/time_series_forecasting.py

# 6. Build formatted Excel financial workbook
python src/analysis/generate_excel_report.py

# 7. Run automated unit & integration tests
pytest tests -v
```

---

## 8. GitHub Upload Commands

```bash
git init
git add .
git commit -m "feat: complete India Digital Payments Intelligence analytics pipeline"
git branch -M main
git remote add origin https://github.com/<your-username>/india-digital-payments-analytics.git
git push -u origin main
```

---

## 9. Limitations & Future Work

- **Aggregate Public Granularity:** Official NPCI/RBI tables do not publicly disclose bank-wise, state-wise, or merchant-category-code (MCC) breakdowns; thus, no granular dimensions were fabricated.
- **Future Enhancements:** Integrating live RBI DBIE API connectors, Credit-on-UPI (RuPay) split tracking, and automated anomaly alerting via Streamlit.
