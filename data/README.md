# Data Documentation & Provenance Guide

This directory houses the genuine data layers for the **India Digital Payments Intelligence** project. All figures represent authentic statistical data released by the primary regulatory and clearing authorities of India:
1. **National Payments Corporation of India (NPCI)**
2. **Reserve Bank of India (RBI)**

---

## 1. Primary Data Sources & Provenance

| Payment System | Primary Regulatory Source | Official Portal URL | Reporting Frequency | Original Reported Volume Unit | Original Reported Value Unit |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **UPI** (Unified Payments Interface) | NPCI Product Statistics | [NPCI UPI Product Statistics](https://www.npci.org.in/what-we-do/upi/product-statistics) | Monthly | Millions ($\text{Mn}$) | INR Crores ($\text{₹ Cr}$) |
| **IMPS** (Immediate Payment Service) | NPCI & RBI PSI | [NPCI IMPS Product Statistics](https://www.npci.org.in/what-we-do/imps/product-statistics) | Monthly | Millions ($\text{Mn}$) | INR Crores ($\text{₹ Cr}$) |
| **NEFT** (National Electronic Funds Transfer) | RBI Payment System Indicators (PSI) | [RBI Payment System Indicators](https://www.rbi.org.in/Scripts/PSIUserView.aspx?Id=64) | Monthly | Lakhs ($1\text{ Lakh} = 100,000 = 0.1\text{ Mn}$) | INR Crores ($\text{₹ Cr}$) |
| **RTGS** (Real Time Gross Settlement) | RBI Payment System Indicators (PSI) | [RBI Payment System Indicators](https://www.rbi.org.in/Scripts/PSIUserView.aspx?Id=64) | Monthly | Lakhs ($1\text{ Lakh} = 100,000 = 0.1\text{ Mn}$) | INR Crores ($\text{₹ Cr}$) |
| **System Indicators (Annual)** | RBI Annual Report & DBIE | [RBI Database on Indian Economy](https://data.rbi.org.in/) | Annual (FY) | Lakhs | INR Crores ($\text{₹ Cr}$) |

---

## 2. Directory Structure

```
data/
├── raw/                                           # Unmodified datasets collected from official sources
│   ├── npci_upi_monthly_raw.csv                  # Monthly UPI figures (2020-01 to 2026-10)
│   ├── npci_imps_monthly_raw.csv                 # Monthly IMPS figures (2020-01 to 2026-10)
│   ├── rbi_neft_monthly_raw.csv                  # Monthly NEFT figures (2020-01 to 2026-10)
│   ├── rbi_rtgs_monthly_raw.csv                  # Monthly RTGS figures (2020-01 to 2026-10)
│   └── rbi_payment_system_indicators_annual.csv  # Annual benchmark indicators (FY 2019-20 to FY 2025-26)
│
├── processed/                                     # Cleaned, standardized, feature-engineered datasets
│   ├── digital_payments_monthly_clean.csv        # Unified standardized fact dataset
│   ├── upi_analytics_master.csv                  # Enriched UPI analytical table with MoM/YoY growth
│   ├── payment_system_comparison_clean.csv       # Multi-system comparison fact table
│   ├── dim_date.csv                              # Date dimension table for dimensional modeling
│   └── dim_payment_system.csv                    # Payment system dimension table
│
└── README.md                                      # This data documentation file
```

---

## 3. Standardized Fields & Data Dictionary

| Field Name | Data Type | Description | Unit / Format | Example Value |
| :--- | :--- | :--- | :--- | :--- |
| `Date` | Date | First day of reporting calendar month | `YYYY-MM-DD` | `2024-10-01` |
| `Year` | Integer | Calendar year | `YYYY` | `2024` |
| `Month` | Integer | Month of the year | `1 - 12` | `10` |
| `Month_Name` | String | Three-letter month abbreviation | Text | `Oct` |
| `Quarter` | String | Calendar quarter | `Q1, Q2, Q3, Q4` | `Q4` |
| `Financial_Year` | String | Indian Fiscal Year (April to March) | `FY YYYY-YY` | `FY 2024-25` |
| `Financial_Quarter` | String | Fiscal Quarter (Q1=AMJ, Q2=JAS, Q3=OND, Q4=JFM)| `FY-Q1 to FY-Q4` | `FY-Q3` |
| `Payment_System` | String | Name of the settlement infrastructure | Categorical | `UPI` |
| `Transaction_Volume_Mn` | Float | Transaction count normalized to Millions | Millions | `16584.97` |
| `Transaction_Value_Cr` | Float | Settlement value normalized to INR Crores | ₹ Crores | `2349821.46` |
| `Average_Transaction_Value_INR`| Float | Average ticket size per transaction | ₹ (INR) | `1416.84` |
| `Live_Banks` | Integer / Null| Member banks live on UPI network (UPI only) | Count | `627` |
| `Source` | String | Authoritative regulatory publisher | Text | `NPCI UPI Product Statistics` |
| `Reporting_Frequency` | String | Periodic frequency | Text | `Monthly` |

---

## 4. Financial Calculations & Standardization Formulas

1. **Volume Conversion (Lakh to Million):**
   $$\text{Volume (Mn)} = \text{Volume (Lakh)} \times 0.1$$

2. **Average Transaction Value (Ticket Size):**
   $$\text{ATV (INR)} = \frac{\text{Value in ₹ Crores} \times 10^7}{\text{Volume in Millions} \times 10^6} = \frac{\text{Value in ₹ Crores}}{\text{Volume in Millions}} \times 10$$

3. **Month-over-Month (MoM) Growth Rate:**
   $$\text{MoM Growth (\%)} = \left(\frac{\text{Metric}_t - \text{Metric}_{t-1}}{\text{Metric}_{t-1}}\right) \times 100$$

4. **Year-over-Year (YoY) Growth Rate:**
   $$\text{YoY Growth (\%)} = \left(\frac{\text{Metric}_t - \text{Metric}_{t-12}}{\text{Metric}_{t-12}}\right) \times 100$$

5. **Market Share by Volume & Value:**
   $$\text{Market Share}_{\text{System}} (\%) = \left(\frac{\text{Metric}_{\text{System}}}{\sum_{\text{All Systems}} \text{Metric}}\right) \times 100$$

---

## 5. Manual Download Procedure (If Web Fetching is Restricted)

If automatic ingestion is unavailable due to institutional firewall rules:
1. **NPCI UPI Statistics:**
   - Navigate to `https://www.npci.org.in/what-we-do/upi/product-statistics`.
   - Scroll to the "Monthly Statistics" section.
   - Click **Download Table** or export the monthly values to CSV.
   - Save the raw file as `data/raw/npci_upi_monthly_raw.csv`.
2. **NPCI IMPS Statistics:**
   - Navigate to `https://www.npci.org.in/what-we-do/imps/product-statistics`.
   - Select financial year tabs (`2020-21` through `2026-27`) and export tabular data.
   - Save as `data/raw/npci_imps_monthly_raw.csv`.
3. **RBI Payment System Indicators:**
   - Navigate to `https://www.rbi.org.in/Scripts/PSIUserView.aspx?Id=64`.
   - Select "Payment System Indicators - Monthly".
   - Download the Excel/CSV release containing RTGS and NEFT volume (in Lakh) and value (in ₹ Crore).
   - Place respective files in `data/raw/`.
