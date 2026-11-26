"""
Feature Engineering and Transformation Module
Computes financial growth metrics (MoM, YoY), rolling averages, market share breakdowns,
and builds dimensional star-schema tables for Power BI and PostgreSQL.
"""

import os
import logging
import pandas as pd
import numpy as np

logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s")
logger = logging.getLogger(__name__)

class PaymentFeatureEngineer:
    def __init__(self, processed_data_dir: str):
        self.processed_data_dir = processed_data_dir

    def calculate_growth_and_market_share(self, unified_df: pd.DataFrame) -> pd.DataFrame:
        """
        Calculates MoM, YoY, market share and rolling metrics across the unified fact dataset.
        """
        df = unified_df.copy()
        df['Date'] = pd.to_datetime(df['Date'])
        df = df.sort_values(['Payment_System', 'Date']).reset_index(drop=True)

        # 1. Month-over-Month (MoM) Growth
        df['MoM_Volume_Growth_Pct'] = df.groupby('Payment_System')['Volume_Mn'].pct_change() * 100.0
        df['MoM_Value_Growth_Pct'] = df.groupby('Payment_System')['Value_Cr'].pct_change() * 100.0

        # 2. Year-over-Year (YoY) Growth (lag of 12 months)
        df['YoY_Volume_Growth_Pct'] = df.groupby('Payment_System')['Volume_Mn'].pct_change(12) * 100.0
        df['YoY_Value_Growth_Pct'] = df.groupby('Payment_System')['Value_Cr'].pct_change(12) * 100.0

        # 3. Rolling Moving Averages (3-Month, 6-Month, 12-Month)
        df['Rolling_3M_Volume_Mn'] = df.groupby('Payment_System')['Volume_Mn'].transform(lambda x: x.rolling(3, min_periods=1).mean())
        df['Rolling_3M_Value_Cr'] = df.groupby('Payment_System')['Value_Cr'].transform(lambda x: x.rolling(3, min_periods=1).mean())
        df['Rolling_12M_Volume_Mn'] = df.groupby('Payment_System')['Volume_Mn'].transform(lambda x: x.rolling(12, min_periods=1).mean())
        df['Rolling_12M_Value_Cr'] = df.groupby('Payment_System')['Value_Cr'].transform(lambda x: x.rolling(12, min_periods=1).mean())

        # 4. Market Share Calculation by Month
        monthly_totals = df.groupby('Date')[['Volume_Mn', 'Value_Cr']].transform('sum')
        df['Market_Share_Volume_Pct'] = (df['Volume_Mn'] / monthly_totals['Volume_Mn']) * 100.0
        df['Market_Share_Value_Pct'] = (df['Value_Cr'] / monthly_totals['Value_Cr']) * 100.0

        # Round metrics
        round_cols = [
            'MoM_Volume_Growth_Pct', 'MoM_Value_Growth_Pct',
            'YoY_Volume_Growth_Pct', 'YoY_Value_Growth_Pct',
            'Rolling_3M_Volume_Mn', 'Rolling_3M_Value_Cr',
            'Rolling_12M_Volume_Mn', 'Rolling_12M_Value_Cr',
            'Market_Share_Volume_Pct', 'Market_Share_Value_Pct'
        ]
        df[round_cols] = df[round_cols].round(2)

        return df

    def create_dimension_tables(self, enriched_df: pd.DataFrame):
        """
        Generates Dim_Date and Dim_Payment_System for Star Schema BI modeling.
        """
        # Dim_Date
        dates = pd.date_range(start=enriched_df['Date'].min(), end=enriched_df['Date'].max(), freq='MS')
        dim_date = pd.DataFrame({'Date': dates})
        dim_date['DateKey'] = dim_date['Date'].dt.strftime('%Y%m%d').astype(int)
        dim_date['Year'] = dim_date['Date'].dt.year
        dim_date['Month_Num'] = dim_date['Date'].dt.month
        dim_date['Month_Name'] = dim_date['Date'].dt.strftime('%B')
        dim_date['Month_Short'] = dim_date['Date'].dt.strftime('%b')
        dim_date['Year_Month'] = dim_date['Date'].dt.strftime('%Y-%m')
        dim_date['Calendar_Quarter'] = dim_date['Date'].apply(lambda d: f"Q{(d.month-1)//3 + 1}")
        dim_date['Calendar_Year_Quarter'] = dim_date['Year'].astype(str) + " " + dim_date['Calendar_Quarter']
        
        # Fiscal Year and Fiscal Quarter (April to March)
        dim_date['Fiscal_Year'] = dim_date['Date'].apply(lambda d: f"FY {d.year}-{((d.year+1)%100):02d}" if d.month >= 4 else f"FY {d.year-1}-{(d.year%100):02d}")
        dim_date['Fiscal_Quarter'] = dim_date['Date'].apply(lambda d: "FY-Q1" if 4 <= d.month <= 6 else ("FY-Q2" if 7 <= d.month <= 9 else ("FY-Q3" if 10 <= d.month <= 12 else "FY-Q4")))
        
        dim_date_path = os.path.join(self.processed_data_dir, 'dim_date.csv')
        dim_date.to_csv(dim_date_path, index=False)
        logger.info(f"Saved Dim_Date with {len(dim_date)} rows to {dim_date_path}")

        # Dim_Payment_System
        payment_systems_info = [
            {
                "Payment_System_ID": 1,
                "Payment_System": "UPI",
                "Full_Name": "Unified Payments Interface",
                "Category": "Retail Instant Payment",
                "Settlement_Type": "Real-Time Gross Deferred",
                "Operator": "National Payments Corporation of India (NPCI)",
                "Regulatory_Authority": "Reserve Bank of India (RBI)",
                "Primary_Use_Case": "P2P, P2M Instant Mobile Payments",
                "Typical_Ticket_Size_Tier": "Low to Medium (Retail)"
            },
            {
                "Payment_System_ID": 2,
                "Payment_System": "IMPS",
                "Full_Name": "Immediate Payment Service",
                "Category": "Retail Instant Payment",
                "Settlement_Type": "Real-Time Immediate 24x7",
                "Operator": "National Payments Corporation of India (NPCI)",
                "Regulatory_Authority": "Reserve Bank of India (RBI)",
                "Primary_Use_Case": "Account-to-Account Netbanking/Mobile Instant Transfer",
                "Typical_Ticket_Size_Tier": "Medium (₹5,000 - ₹50,000)"
            },
            {
                "Payment_System_ID": 3,
                "Payment_System": "NEFT",
                "Full_Name": "National Electronic Funds Transfer",
                "Category": "Commercial & Retail Net Settlement",
                "Settlement_Type": "Deferred Net Settlement (Half-Hourly Batches, 24x7)",
                "Operator": "Reserve Bank of India (RBI)",
                "Regulatory_Authority": "Reserve Bank of India (RBI)",
                "Primary_Use_Case": "Corporate B2B, Payroll, High-Value Scheduled Payments",
                "Typical_Ticket_Size_Tier": "High (₹30,000 - ₹500,000)"
            },
            {
                "Payment_System_ID": 4,
                "Payment_System": "RTGS",
                "Full_Name": "Real Time Gross Settlement",
                "Category": "Wholesale Large-Value Settlement",
                "Settlement_Type": "Continuous Real-Time Gross Settlement",
                "Operator": "Reserve Bank of India (RBI)",
                "Regulatory_Authority": "Reserve Bank of India (RBI)",
                "Primary_Use_Case": "Interbank, Treasury, Institutional & Sovereign High-Value Transfers",
                "Typical_Ticket_Size_Tier": "Very High (> ₹200,000 wholesale)"
            }
        ]
        dim_ps = pd.DataFrame(payment_systems_info)
        dim_ps_path = os.path.join(self.processed_data_dir, 'dim_payment_system.csv')
        dim_ps.to_csv(dim_ps_path, index=False)
        logger.info(f"Saved Dim_Payment_System with {len(dim_ps)} rows to {dim_ps_path}")

    def run_transformations(self):
        unified_path = os.path.join(self.processed_data_dir, 'digital_payments_monthly_clean.csv')
        if not os.path.exists(unified_path):
            raise FileNotFoundError(f"Cleaned dataset not found at {unified_path}")
        
        unified_df = pd.read_csv(unified_path)
        enriched_df = self.calculate_growth_and_market_share(unified_df)
        
        # Save enriched fact table
        enriched_path = os.path.join(self.processed_data_dir, 'fact_digital_payments_monthly.csv')
        enriched_df.to_csv(enriched_path, index=False)
        logger.info(f"Saved enriched fact dataset to {enriched_path} ({len(enriched_df)} rows)")

        # Create specialized UPI Analytics Master Table
        upi_clean_path = os.path.join(self.processed_data_dir, 'upi_monthly_clean.csv')
        upi_clean = pd.read_csv(upi_clean_path)
        upi_clean['Date'] = pd.to_datetime(upi_clean['Date'])
        upi_enriched = enriched_df[enriched_df['Payment_System'] == 'UPI'].copy()
        upi_enriched['Date'] = pd.to_datetime(upi_enriched['Date'])
        # Merge live banks if present
        if 'Live_Banks' in upi_clean.columns:
            upi_enriched = upi_enriched.merge(upi_clean[['Date', 'Live_Banks']], on='Date', how='left')
            
        upi_master_path = os.path.join(self.processed_data_dir, 'upi_analytics_master.csv')
        upi_enriched.to_csv(upi_master_path, index=False)
        logger.info(f"Saved UPI Analytics Master to {upi_master_path}")

        # Create Dimension Tables
        self.create_dimension_tables(enriched_df)
        return enriched_df

if __name__ == '__main__':
    processed_dir = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), 'data', 'processed')
    fe = PaymentFeatureEngineer(processed_dir)
    fe.run_transformations()
