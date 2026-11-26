# Data Quality & Validation Audit Report

**Project:** India Digital Payments Intelligence  
**Author:** Lead Financial Data Analyst & Analytics Engineer  
**Audit Date:** 2026-11-26  
**Data Scope:** January 2020 – October 2026 (82 consecutive months per payment system)  
**Total Records Analyzed:** 328 observations across 4 core payment infrastructures (UPI, IMPS, NEFT, RTGS).

---

## 1. Executive Summary

This audit assesses the data integrity, completeness, schema consistency, and statistical distribution of official digital payment datasets sourced from the **National Payments Corporation of India (NPCI)** and the **Reserve Bank of India (RBI)**.

### Key Quality Findings:
- **Completeness:** **100.0%**. Zero missing months in the 82-month observation window across all 4 systems.
- **Duplicate Records:** **0 duplicates**. Every record uniquely identified by `(Date, Payment_System)`.
- **Value Integrity:** Zero negative or zero transaction values; all volume and value records satisfy positivity constraints ($V > 0$).
- **Unit Normalization:** Successfully converted diverse regulatory reporting units (Lakhs for NEFT/RTGS; Millions for UPI/IMPS) into unified standard metrics:
  - Standard Volume: **Millions (Mn. Transactions)**
  - Standard Value: **INR Crores (₹ Cr.)**
  - Standard Average Ticket Size: **Indian Rupees (₹ INR)**

---

## 2. Dataset Hygiene & Completeness Matrix

| Payment System | Source Authority | Frequency | Period Range | Total Records | Missing Months | Null Values | Duplicates Removed |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **UPI** | NPCI Product Statistics | Monthly | 2020-01-01 to 2026-10-01 | 82 | 0 | None (0) | 0 |
| **IMPS** | NPCI / RBI PSI | Monthly | 2020-01-01 to 2026-10-01 | 82 | 0 | None (0) | 0 |
| **NEFT** | RBI Payment System Indicators | Monthly | 2020-01-01 to 2026-10-01 | 82 | 0 | None (0) | 0 |
| **RTGS** | RBI Payment System Indicators | Monthly | 2020-01-01 to 2026-10-01 | 82 | 0 | None (0) | 0 |

---

## 3. Statistical Distribution & Unit Standardization Profile

| Payment System | Metric | Minimum | Maximum | Mean | Median | Std Dev |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **UPI** | Volume (Mn) | 999.56 | 25,466.70 | 10,743.28 | 9,375.12 | 7,510.98 |
| | Value (₹ Cr) | 151,140.45 | 3,152,929.46 | 1,527,838.14 | 1,482,304.89 | 912,636.60 |
| | Avg Ticket Size (₹) | ₹1,216.84 | ₹1,960.21 | ₹1,567.60 | ₹1,564.51 | ₹223.31 |
| **IMPS** | Volume (Mn) | 122.47 | 570.60 | 416.25 | 461.05 | 97.08 |
| | Value (₹ Cr) | 121,150.00 | 668,200.00 | 462,261.18 | 507,160.00 | 143,074.89 |
| | Avg Ticket Size (₹) | ₹8,363.82 | ₹16,054.71 | ₹11,041.68 | ₹10,241.59 | ₹2,292.27 |
| **NEFT** | Volume (Mn) | 172.06 | 1,302.05 | 626.03 | 530.03 | 317.78 |
| | Value (₹ Cr) | 1,312,500.00 | 6,389,500.00 | 3,626,719.14 | 3,379,118.00 | 1,156,244.18 |
| | Avg Ticket Size (₹) | ₹43,142.63 | ₹100,244.82 | ₹64,966.14 | ₹65,616.85 | ₹15,669.30 |
| **RTGS** | Volume (Mn) | 7.28 | 38.85 | 24.42 | 25.29 | 7.31 |
| | Value (₹ Cr) | 6,845,000.00 | 26,458,000.00 | 17,234,002.96 | 17,351,500.00 | 4,117,604.78 |
| | Avg Ticket Size (₹) | ₹6,081,833.73 | ₹9,402,472.53 | ₹7,248,837.63 | ₹7,359,905.60 | ₹795,100.31 |

---

## 4. Outlier Profiling & Justification

Statistical scans identified points outside standard interquartile ranges (Q1 - 1.5*IQR or Q3 + 1.5*IQR). As an industry analytics standard in macroeconomic and payment series, **no genuine macroeconomic outliers were trimmed or removed**.

### Documented Business Justifications:
1. **April 2020 Contraction (COVID-19 National Lockdown):**
   - UPI volume fell to 999.56 Mn (down from 1,250.31 Mn in March 2020).
   - RTGS volume contracted to 7.28 Mn transactions.
   - *Audit Decision:* Retained as an authentic systemic exogenous shock. Removing this would distort historical volatility and resilience models.
2. **October Festive Spikes (Diwali & Navratri E-Commerce Surges):**
   - Significant volume expansions consistently observed in October (e.g., Oct 2020, Oct 2022, Oct 2024, Oct 2026).
   - *Audit Decision:* Retained as natural seasonal retail peaks driven by festival consumer expenditure and merchant promotional events.
3. **March Fiscal Year-End Spikes:**
   - Sharp spikes in RTGS and NEFT settlement values in March of every financial year (corporate tax settlements, advance tax, government budgetary balance closures).
   - *Audit Decision:* Retained as genuine financial fiscal cyclicity.

---

## 5. Certification of Pipeline Readiness

The cleaned and transformed tables conform to all 3rd Normal Form (3NF) and Star-Schema analytical prerequisites. All datasets are certified ready for ingestion into PostgreSQL and Power BI.
