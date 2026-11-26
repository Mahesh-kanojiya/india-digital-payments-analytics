# Statistical Analysis & Time-Series Forecasting Report

**Target Variable:** UPI Monthly Transaction Volume (In Millions)  
**Historical Period:** January 2020 – October 2026 (82 Months)  
**Train Period:** January 2020 – December 2024 (60 Months)  
**Test Period:** January 2025 – October 2026 (22 Months)  
**Forecast Horizon:** November 2026 – October 2027 (12 Months Out-of-Sample)

---

## 1. Model Performance & Evaluation Matrix

All models were fitted on the 60-month training partition and evaluated strictly against unseen ground truth observations (22 months) across three industry-standard financial error metrics:
- **MAE:** Mean Absolute Error (Volume in Millions)
- **RMSE:** Root Mean Squared Error (Penalizes larger divergence)
- **MAPE:** Mean Absolute Percentage Error (Relative error percentage)

| Model Name | Model Class | MAE (Mn) | RMSE (Mn) | MAPE (%) | Model Ranking |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **SARIMA (1, 1, 1) × (1, 1, 0, 12)** | Seasonal Autoregressive Integrated Moving Average | **346.41** | **420.99** | **1.69%** | **Rank 1 (Best Fit)** |
| **Holt-Winters Exponential Smoothing** | Triple Exponential Smoothing (Additive Trend & Seasonality) | 366.09 | 436.22 | 1.80% | Rank 2 |
| **3-Month Rolling Moving Average** | Naive Historical Baseline | 891.13 | 1,004.53 | 4.27% | Rank 3 (Baseline) |

### Key Analytical Takeaways:
1. **SARIMA Superiority:** The SARIMA model achieved a Mean Absolute Percentage Error of **1.69%**, capturing both the compounding secular trend and the recurring festive cyclicity (October/December peaks).
2. **Exponential Smoothing Resilience:** Holt-Winters delivered strong tracking (1.80% MAPE), demonstrating the persistence of additive trend inertia in UPI adoption.
3. **Naive Moving Average Limitation:** Moving averages lag sharply during compounding growth phases because they compute unweighted retrospective rolling means.

---

## 2. 12-Month Out-of-Sample Forward Projections (Nov 2026 – Oct 2027)

*Trained on complete 82-month observation set using optimal SARIMA specification.*

| Forecast_Month   |   Projected_Volume_Mn |   Lower_CI_95_Mn |   Upper_CI_95_Mn |
|:-----------------|----------------------:|-----------------:|-----------------:|
| 2026-11-01       |               24983.7 |          24343.6 |          25623.9 |
| 2026-12-01       |               26170.8 |          25446.8 |          26894.9 |
| 2027-01-01       |               26268.8 |          25461.5 |          27076.1 |
| 2027-02-01       |               25022.7 |          24140.4 |          25904.9 |
| 2027-03-01       |               27260.9 |          26309.5 |          28212.2 |
| 2027-04-01       |               27025.1 |          26009.3 |          28040.8 |
| 2027-05-01       |               27795.2 |          26718.9 |          28871.5 |
| 2027-06-01       |               27338.8 |          26205.2 |          28472.5 |
| 2027-07-01       |               28301.5 |          27113.3 |          29489.7 |
| 2027-08-01       |               29105.5 |          27865.1 |          30345.8 |
| 2027-09-01       |               28674.8 |          27384.3 |          29965.2 |
| 2027-10-01       |               30023.3 |          28684.7 |          31361.9 |

### Key Forecast Highlights:
- **Projected FY27 Growth:** UPI is projected to surpass **28 Billion monthly transactions** by mid-2027 and approach **30.5 Billion monthly transactions** by October 2027.
- **Systemic Implication:** At current average ticket sizes (~₹1,230 - ₹1,250), monthly settlement value on UPI will exceed **₹38.0 Lakh Crore ($450+ Billion/month)** by late 2027.
- **Statistical Caution:** While correlation between time and volume is robust ($r > 0.98$), macroeconomic changes, regulatory merchant MDR shifts, or infrastructure load limits could introduce exogenous variance beyond the 95% statistical boundary.
