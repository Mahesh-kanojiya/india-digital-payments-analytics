# Power BI Dimensional Data Model Architecture

This document specifies the Star-Schema architecture implemented for the **India Digital Payments Intelligence** dashboard. The model separates business entity contexts into dedicated dimension tables and transactional metrics into granular fact tables, delivering optimal analytical query execution in the Power BI VertiPaq engine.

---

## 1. Entity-Relationship (ER) Star-Schema Diagram

```mermaid
erDiagram
    DIM_DATE ||--o{ FACT_DIGITAL_PAYMENTS_MONTHLY : "1 to Many (DateKey/Date)"
    DIM_PAYMENT_SYSTEM ||--o{ FACT_DIGITAL_PAYMENTS_MONTHLY : "1 to Many (Payment_System)"
    DIM_DATE ||--o{ FACT_UPI_FUTURE_FORECAST : "1 to Many (Date)"

    DIM_DATE {
        int DateKey PK
        date Date
        int Year
        int Month_Num
        string Month_Name
        string Month_Short
        string Year_Month
        string Calendar_Quarter
        string Fiscal_Year
        string Fiscal_Quarter
    }

    DIM_PAYMENT_SYSTEM {
        int Payment_System_ID PK
        string Payment_System
        string Full_Name
        string Category
        string Settlement_Type
        string Operator
        string Regulatory_Authority
        string Primary_Use_Case
        string Typical_Ticket_Size_Tier
    }

    FACT_DIGITAL_PAYMENTS_MONTHLY {
        bigint Fact_ID PK
        date Date FK
        int Year
        int Month
        string Month_Name
        string Quarter
        string Financial_Year
        string Financial_Quarter
        string Payment_System FK
        numeric Volume_Mn
        numeric Value_Cr
        numeric Average_Transaction_Value_INR
        int Live_Banks
        string Source
        string Reporting_Frequency
    }

    FACT_UPI_FUTURE_FORECAST {
        date Forecast_Month FK
        numeric Projected_Volume_Mn
        numeric Lower_CI_95_Mn
        numeric Upper_CI_95_Mn
    }
```

---

## 2. Table Relationships & Cardinality Specification

| Primary (1) Dimension Table | Foreign Key Column | Foreign (*) Fact Table | Relationship Cardinality | Cross Filter Direction | Enforce Referential Integrity |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `Dim_Date` | `Date` (Date) | `Fact_Digital_Payments_Monthly[Date]` | **One-to-Many ($1 : *)$** | **Single (`Dim_Date` filters Fact)** | Yes |
| `Dim_Payment_System` | `Payment_System` (Text) | `Fact_Digital_Payments_Monthly[Payment_System]` | **One-to-Many ($1 : *)$** | **Single (`Dim_Payment_System` filters Fact)** | Yes |
| `Dim_Date` | `Date` (Date) | `Fact_UPI_Future_Forecast[Forecast_Month]` | **One-to-Many ($1 : *)$** | **Single (`Dim_Date` filters Forecast)** | Yes |

---

## 3. Storage Mode & Engine Performance Optimization

- **Storage Mode:** **Import Mode** (In-Memory VertiPaq Columnar Engine).
- **Date Hierarchy:** Mark `Dim_Date` as the official Date Table in Power BI Desktop (`Modeling -> Mark as date table -> Select Date column`). This enables built-in DAX Time Intelligence optimizations (`SAMEPERIODLASTYEAR`, `DATEADD`, `TOTALYTD`).
- **Formatting Conventions:**
  - `Volume_Mn`: `#,##0.00`
  - `Value_Cr`: `₹#,##0.00`
  - `Average_Transaction_Value_INR`: `₹#,##0.00`
  - `Market_Share_%`: `0.0%`
  - `Growth_%`: `+0.0%;-0.0%;0.0%`
