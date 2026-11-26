# DAX Measures Library for Power BI Desktop

This document contains production-grade Data Analysis Expressions (DAX) measures developed for the **India Digital Payments Intelligence** Power BI solution. All measures are optimized for tabular performance, eliminate circular references, utilize standard `DIVIDE` defensive math, and leverage standard Time Intelligence.

---

## 1. Core Fact Measures (Aggregations)

```dax
// ----------------------------------------------------------------------------
// 1. Total Transaction Volume in Millions
// ----------------------------------------------------------------------------
Total Volume (Mn) = 
SUM ( 'Fact_Digital_Payments_Monthly'[Volume_Mn] )

// ----------------------------------------------------------------------------
// 2. Total Transaction Volume in Billions (Formatted for Executive KPI Cards)
// ----------------------------------------------------------------------------
Total Volume (Bn) = 
DIVIDE ( [Total Volume (Mn)], 1000, 0 )

// ----------------------------------------------------------------------------
// 3. Total Transaction Value in INR Crores
// ----------------------------------------------------------------------------
Total Value (Cr) = 
SUM ( 'Fact_Digital_Payments_Monthly'[Value_Cr] )

// ----------------------------------------------------------------------------
// 4. Total Transaction Value in Lakh Crores
// ----------------------------------------------------------------------------
Total Value (Lakh Cr) = 
DIVIDE ( [Total Value (Cr)], 100000, 0 )

// ----------------------------------------------------------------------------
// 5. Total Transaction Value in Trillion INR (₹ Trillion)
// ----------------------------------------------------------------------------
Total Value (₹ Trillion) = 
DIVIDE ( [Total Value (Cr)], 100000, 0 )

// ----------------------------------------------------------------------------
// 6. Overall Average Transaction Value (Ticket Size in ₹ INR)
// ----------------------------------------------------------------------------
Average Ticket Size (INR) = 
DIVIDE (
    [Total Value (Cr)] * 10000000,   // ₹ Crores converted to Rupees
    [Total Volume (Mn)] * 1000000,   // Millions converted to Transaction Count
    0
)
```

---

## 2. UPI Specific Core Measures

```dax
// ----------------------------------------------------------------------------
// 7. UPI Monthly Transaction Volume (Mn)
// ----------------------------------------------------------------------------
UPI Volume (Mn) = 
CALCULATE (
    [Total Volume (Mn)],
    'Dim_Payment_System'[Payment_System] = "UPI"
)

// ----------------------------------------------------------------------------
// 8. UPI Monthly Transaction Value (₹ Cr)
// ----------------------------------------------------------------------------
UPI Value (Cr) = 
CALCULATE (
    [Total Value (Cr)],
    'Dim_Payment_System'[Payment_System] = "UPI"
)

// ----------------------------------------------------------------------------
// 9. UPI Average Transaction Value (Ticket Size in ₹ INR)
// ----------------------------------------------------------------------------
UPI Ticket Size (INR) = 
CALCULATE (
    [Average Ticket Size (INR)],
    'Dim_Payment_System'[Payment_System] = "UPI"
)

// ----------------------------------------------------------------------------
// 10. Max Live Member Banks on UPI Network
// ----------------------------------------------------------------------------
UPI Live Member Banks = 
MAX ( 'Fact_Digital_Payments_Monthly'[Live_Banks] )
```

---

## 3. Time Intelligence Measures (MoM, YoY, YTD, Moving Averages)

```dax
// ----------------------------------------------------------------------------
// 11. UPI Volume in Prior Month (PM)
// ----------------------------------------------------------------------------
UPI Volume PM = 
CALCULATE (
    [UPI Volume (Mn)],
    DATEADD ( 'Dim_Date'[Date], -1, MONTH )
)

// ----------------------------------------------------------------------------
// 12. UPI Volume Month-over-Month Growth % (MoM)
// ----------------------------------------------------------------------------
UPI Volume MoM % = 
VAR CurrentVol = [UPI Volume (Mn)]
VAR PreviousVol = [UPI Volume PM]
RETURN
    IF (
        ISBLANK ( PreviousVol ) || PreviousVol = 0,
        BLANK (),
        DIVIDE ( CurrentVol - PreviousVol, PreviousVol )
    )

// ----------------------------------------------------------------------------
// 13. UPI Value Month-over-Month Growth % (MoM)
// ----------------------------------------------------------------------------
UPI Value MoM % = 
VAR CurrentVal = [UPI Value (Cr)]
VAR PreviousVal = 
    CALCULATE (
        [UPI Value (Cr)],
        DATEADD ( 'Dim_Date'[Date], -1, MONTH )
    )
RETURN
    IF (
        ISBLANK ( PreviousVal ) || PreviousVal = 0,
        BLANK (),
        DIVIDE ( CurrentVal - PreviousVal, PreviousVal )
    )

// ----------------------------------------------------------------------------
// 14. UPI Volume in Prior Year (PY)
// ----------------------------------------------------------------------------
UPI Volume PY = 
CALCULATE (
    [UPI Volume (Mn)],
    SAMEPERIODLASTYEAR ( 'Dim_Date'[Date] )
)

// ----------------------------------------------------------------------------
// 15. UPI Volume Year-over-Year Growth % (YoY)
// ----------------------------------------------------------------------------
UPI Volume YoY % = 
VAR CurrentVol = [UPI Volume (Mn)]
VAR PriorYearVol = [UPI Volume PY]
RETURN
    IF (
        ISBLANK ( PriorYearVol ) || PriorYearVol = 0,
        BLANK (),
        DIVIDE ( CurrentVol - PriorYearVol, PriorYearVol )
    )

// ----------------------------------------------------------------------------
// 16. UPI Value Year-over-Year Growth % (YoY)
// ----------------------------------------------------------------------------
UPI Value YoY % = 
VAR CurrentVal = [UPI Value (Cr)]
VAR PriorYearVal = 
    CALCULATE (
        [UPI Value (Cr)],
        SAMEPERIODLASTYEAR ( 'Dim_Date'[Date] )
    )
RETURN
    IF (
        ISBLANK ( PriorYearVal ) || PriorYearVal = 0,
        BLANK (),
        DIVIDE ( CurrentVal - PriorYearVal, PriorYearVal )
    )

// ----------------------------------------------------------------------------
// 17. Year-to-Date Transaction Volume (YTD)
// ----------------------------------------------------------------------------
UPI Volume YTD = 
TOTALYTD ( [UPI Volume (Mn)], 'Dim_Date'[Date] )

// ----------------------------------------------------------------------------
// 18. Fiscal Year-to-Date Transaction Volume (Fiscal YTD - Starts April 1)
// ----------------------------------------------------------------------------
UPI Volume Fiscal YTD = 
TOTALYTD ( [UPI Volume (Mn)], 'Dim_Date'[Date], "03-31" )

// ----------------------------------------------------------------------------
// 19. 3-Month Rolling Average UPI Volume (Smoothing Seasonal Noise)
// ----------------------------------------------------------------------------
UPI Volume 3M Moving Avg = 
AVERAGEX (
    DATESINPERIOD (
        'Dim_Date'[Date],
        LASTDATE ( 'Dim_Date'[Date] ),
        -3,
        MONTH
    ),
    [UPI Volume (Mn)]
)

// ----------------------------------------------------------------------------
// 20. 12-Month Rolling Average UPI Volume (Annual Trend Baseline)
// ----------------------------------------------------------------------------
UPI Volume 12M Moving Avg = 
AVERAGEX (
    DATESINPERIOD (
        'Dim_Date'[Date],
        LASTDATE ( 'Dim_Date'[Date] ),
        -12,
        MONTH
    ),
    [UPI Volume (Mn)]
)
```

---

## 4. Market Share and Ecosystem Dynamics

```dax
// ----------------------------------------------------------------------------
// 21. Total All-System Volume in Current Context Month
// ----------------------------------------------------------------------------
All Systems Volume (Mn) = 
CALCULATE (
    [Total Volume (Mn)],
    ALL ( 'Dim_Payment_System' )
)

// ----------------------------------------------------------------------------
// 22. Total All-System Value in Current Context Month
// ----------------------------------------------------------------------------
All Systems Value (Cr) = 
CALCULATE (
    [Total Value (Cr)],
    ALL ( 'Dim_Payment_System' )
)

// ----------------------------------------------------------------------------
// 23. Dynamic Payment System Volume Market Share %
// ----------------------------------------------------------------------------
System Volume Market Share % = 
DIVIDE ( [Total Volume (Mn)], [All Systems Volume (Mn)], 0 )

// ----------------------------------------------------------------------------
// 24. Dynamic Payment System Value Market Share %
// ----------------------------------------------------------------------------
System Value Market Share % = 
DIVIDE ( [Total Value (Cr)], [All Systems Value (Cr)], 0 )

// ----------------------------------------------------------------------------
// 25. UPI Specific Volume Market Share %
// ----------------------------------------------------------------------------
UPI Volume Market Share % = 
DIVIDE ( [UPI Volume (Mn)], [All Systems Volume (Mn)], 0 )

// ----------------------------------------------------------------------------
// 26. UPI Specific Value Market Share %
// ----------------------------------------------------------------------------
UPI Value Market Share % = 
DIVIDE ( [UPI Value (Cr)], [All Systems Value (Cr)], 0 )

// ----------------------------------------------------------------------------
// 27. UPI Volume Multiple over IMPS
// ----------------------------------------------------------------------------
UPI to IMPS Volume Multiple = 
VAR UPI_Vol = [UPI Volume (Mn)]
VAR IMPS_Vol = CALCULATE ( [Total Volume (Mn)], 'Dim_Payment_System'[Payment_System] = "IMPS" )
RETURN
    DIVIDE ( UPI_Vol, IMPS_Vol, 0 )

// ----------------------------------------------------------------------------
// 28. RTGS to UPI Value Multiple (Wholesale Hegemony Indicator)
// ----------------------------------------------------------------------------
RTGS to UPI Value Multiple = 
VAR RTGS_Val = CALCULATE ( [Total Value (Cr)], 'Dim_Payment_System'[Payment_System] = "RTGS" )
VAR UPI_Val = [UPI Value (Cr)]
RETURN
    DIVIDE ( RTGS_Val, UPI_Val, 0 )
```

---

## 5. Executive UI Card Formatting & Dynamic Titles

```dax
// ----------------------------------------------------------------------------
// 29. Dynamic YoY Growth Status Arrow & Label
// ----------------------------------------------------------------------------
UPI YoY Growth Card Label = 
VAR GrowthRate = [UPI Volume YoY %]
RETURN
    IF (
        ISBLANK ( GrowthRate ),
        "YoY: N/A",
        IF (
            GrowthRate >= 0,
            "▲ +" & FORMAT ( GrowthRate, "0.0%" ) & " YoY",
            "▼ " & FORMAT ( GrowthRate, "0.0%" ) & " YoY"
        )
    )

// ----------------------------------------------------------------------------
// 30. Dynamic Executive Header Title with Current Sliced Period
// ----------------------------------------------------------------------------
Dynamic Dashboard Header = 
VAR SelectedSystem = SELECTEDVALUE ( 'Dim_Payment_System'[Payment_System], "All Payment Systems" )
VAR MaxDate = MAX ( 'Dim_Date'[Date] )
RETURN
    "Executive Overview | " & SelectedSystem & " | Performance through " & FORMAT ( MaxDate, "MMMM YYYY" )
```
