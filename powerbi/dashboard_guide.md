# Power BI Dashboard Implementation & Visual Design Guide

This guide provides step-by-step instructions to assemble the 5-page **India Digital Payments Intelligence** dashboard in **Power BI Desktop**.

---

## 1. Data Ingestion & Model Setup

1. **Launch Power BI Desktop** (Recommended version: 2024 or later).
2. **Apply Theme:**
   - Go to `View` tab -> `Themes` dropdown -> `Browse for themes`.
   - Select `powerbi/theme.json`.
3. **Load Clean Datasets (`Get Data -> Text/CSV`):**
   - `data/processed/fact_digital_payments_monthly.csv` -> Name table: `Fact_Digital_Payments_Monthly`
   - `data/processed/dim_date.csv` -> Name table: `Dim_Date`
   - `data/processed/dim_payment_system.csv` -> Name table: `Dim_Payment_System`
   - `data/processed/upi_future_12m_forecast.csv` -> Name table: `Fact_UPI_Future_Forecast`
4. **Establish Model Relationships (`Model View`):**
   - Drag `Dim_Date[Date]` to `Fact_Digital_Payments_Monthly[Date]` (1 to Many, Single).
   - Drag `Dim_Payment_System[Payment_System]` to `Fact_Digital_Payments_Monthly[Payment_System]` (1 to Many, Single).
   - Drag `Dim_Date[Date]` to `Fact_UPI_Future_Forecast[Forecast_Month]` (1 to Many, Single).
   - Mark `Dim_Date` as Official Date Table (`Right click Dim_Date -> Mark as date table -> Choose Date`).
5. **Create DAX Measures:**
   - Create a dedicated measure table: `Enter Data -> Table Name: _Measures -> Load`.
   - Paste DAX measures from `powerbi/dax_measures.md`.

---

## 2. Multi-Page Visual Layout Blueprint

Canvas Dimensions for all pages: **16:9 Standard (1280 × 720 px)**.

---

### Page 1: Executive Overview

**Goal:** High-level executive scorecard tracking ecosystem scale, velocity, and market share.

* **Top Navigation & Slicers (Y: 20, Height: 60):**
  - **Fiscal Year Slicer:** `Dim_Date[Fiscal_Year]` (Dropdown or Tile).
  - **Payment System Slicer:** `Dim_Payment_System[Payment_System]` (Multi-select pill buttons).
  - **Dynamic Title Card:** `[Dynamic Dashboard Header]`.
* **Row 1: Executive KPI Cards (Y: 90, Height: 100):**
  - **Card 1 (Total Volume):** `[Total Volume (Bn)]` (Display unit: Billions, Subtext: `[UPI YoY Growth Card Label]`).
  - **Card 2 (Total Value):** `[Total Value (Lakh Cr)]` (Display unit: Lakh ₹ Cr).
  - **Card 3 (Average Ticket Size):** `[Average Ticket Size (INR)]` (Display format: ₹#,##0).
  - **Card 4 (UPI Volume Share):** `[UPI Volume Market Share %]` (Format: 0.0%).
  - **Card 5 (MoM Volume Growth):** `[UPI Volume MoM %]` (Format: +0.0%;-0.0%).
  - **Card 6 (YoY Volume Growth):** `[UPI Volume YoY %]` (Format: +0.0%;-0.0%).
* **Row 2: Dual Core Trend Charts (Y: 210, Height: 480):**
  - **Visual 1 (Left 60% Width, Line and Clustered Column Chart):**
    - Shared X-Axis: `Dim_Date[Date]` (Month-Year).
    - Column Values: `[Total Volume (Mn)]`.
    - Line Values: `[Total Value (Cr)]` (Secondary Y-Axis).
    - Legend: Metric Name.
  - **Visual 2 (Right 40% Width, 100% Stacked Area Chart):**
    - X-Axis: `Dim_Date[Date]`.
    - Y-Axis: `[Total Volume (Mn)]` (Percent of Grand Total).
    - Legend: `Dim_Payment_System[Payment_System]`.
    - Title: *Payment System Volume Mix Migration (UPI Dominance)*.

---

### Page 2: UPI Analytics Deep-Dive

**Goal:** Granular drill-down into UPI adoption, ticket size compression, and banking integration.

* **KPI Header Row (Y: 90, Height: 90):**
  - UPI Current Month Volume, Current Month Value, Current Ticket Size, Live Member Banks (758 banks).
* **Visual 1 (Top Left, Area Chart):**
  - X-Axis: `Dim_Date[Date]`.
  - Y-Axis: `[UPI Volume (Mn)]`.
  - Data Labels: On (Show milestone callouts for 10B, 20B, 25B).
* **Visual 2 (Top Right, Line Chart):**
  - X-Axis: `Dim_Date[Date]`.
  - Y-Axis: `[UPI Ticket Size (INR)]`.
  - Benchmark Line: ₹1,500.
  - Title: *Ticket Size Compression: Transition to Micro-Retail Payments*.
* **Visual 3 (Bottom Left, Clustered Bar Chart):**
  - Y-Axis: `Dim_Date[Calendar_Year_Quarter]`.
  - X-Axis: `[UPI Volume (Mn)]`.
  - Tooltip: `[UPI Volume YoY %]`.
  - Title: *Quarterly Volume Growth Velocity*.
* **Visual 4 (Bottom Right, Line & Scatter Plot):**
  - X-Axis: `Fact_Digital_Payments_Monthly[Live_Banks]`.
  - Y-Axis: `[UPI Volume (Mn)]`.
  - Trendline: Linear regression line.
  - Title: *Network Interoperability: Member Banks vs Monthly Volume*.

---

### Page 3: Payment System Comparison

**Goal:** Contrast retail vs commercial vs wholesale payment mechanisms.

* **Visual 1 (Top Left, Clustered Column Chart):**
  - X-Axis: `Dim_Payment_System[Payment_System]`.
  - Y-Axis: `[Total Volume (Mn)]`.
  - Scale: Logarithmic scale enabled in Y-Axis settings.
  - Title: *Transaction Volume Comparison (Logarithmic Scale)*.
* **Visual 2 (Top Right, Clustered Column Chart):**
  - X-Axis: `Dim_Payment_System[Payment_System]`.
  - Y-Axis: `[Total Value (Cr)]`.
  - Scale: Linear (Lakh ₹ Cr).
  - Title: *Total Settlement Value Comparison (RTGS Wholesale Scale)*.
* **Visual 3 (Bottom Left, Clustered Bar Chart):**
  - Y-Axis: `Dim_Payment_System[Payment_System]`.
  - X-Axis: `[Average Ticket Size (INR)]`.
  - Data Labels: On (RTGS: ₹6.7M, NEFT: ₹48K, IMPS: ₹11K, UPI: ₹1.2K).
  - Title: *Functional Segmentation: Median Ticket Size Comparison*.
* **Visual 4 (Bottom Right, Matrix Table):**
  - Rows: `Dim_Payment_System[Payment_System]`.
  - Values: `[Total Volume (Mn)]`, `[System Volume Market Share %]`, `[Total Value (Cr)]`, `[System Value Market Share %]`, `[Average Ticket Size (INR)]`.
  - Conditional Formatting: Background gradient on Volume Share and Value Share.

---

### Page 4: Financial Trend Analysis & Forecasting

**Goal:** Smoothing, seasonal patterns, anomaly inspection, and 12-month projections.

* **Visual 1 (Top Half, Multi-Line Chart with Forecast):**
  - X-Axis: `Dim_Date[Date]`.
  - Line 1: `[UPI Volume (Mn)]` (Historical Actuals).
  - Line 2: `[UPI Volume 3M Moving Avg]` (Smoothed Trend).
  - Line 3: `[UPI Volume 12M Moving Avg]` (Baseline Secular Trend).
  - Forecast Series: Overlay `Fact_UPI_Future_Forecast[Projected_Volume_Mn]` with Upper and Lower Error Bands.
  - Title: *Long-Term Trend, 12M Moving Averages, and Out-of-Sample Forward Projections*.
* **Visual 2 (Bottom Left, Matrix Heatmap):**
  - Rows: `Dim_Date[Year]`.
  - Columns: `Dim_Date[Month_Short]`.
  - Values: `[UPI Volume (Mn)]`.
  - Conditional Formatting: Blue divergent color scale (Highlights October/December festive surges).
* **Visual 3 (Bottom Right, Table Visual):**
  - Columns: `Date`, `System`, `Volume (Mn)`, `MoM Change %`, `Anomaly Classification`.
  - Filter: `ABS(MoM Change %) >= 10%`.
  - Title: *Macroeconomic Shock and Surge Audit Table*.

---

### Page 5: Business Intelligence & Management Insights

**Goal:** Strategic synthesis for executive stakeholders.

* **Left Half: Key Analytical Findings (Formatted Text & Cards):**
  - Strategic Finding 1: UPI Volume Hegemony (93.5% retail volume share).
  - Strategic Finding 2: RTGS Systemic Value Dominance (72% of financial settlement value).
  - Strategic Finding 3: Ticket Size Stabilization (~₹1,230 retail equilibrium).
  - Strategic Finding 4: Festive Seasonality Multipliers (Q3 OND surges).
* **Right Half: Strategic Recommendations & Action Items:**
  - Recommendation 1: Monetization via Credit-on-UPI and Pre-Sanctioned Credit Lines.
  - Recommendation 2: Core Banking Infrastructure Elasticity for Peak Festive Concurrency.
  - Recommendation 3: Cross-Border Remittance Expansion (UPI-PayNow Linkages).
  - Recommendation 4: Dispute Resolution & Micro-Fraud Velocity Monitoring.
