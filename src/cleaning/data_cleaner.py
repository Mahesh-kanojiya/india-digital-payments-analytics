"""
Data Cleaning and Validation Module
Performs comprehensive data hygiene, schema enforcement, outlier profiling, and consistency checks.
"""

import os
import logging
from typing import Dict, Any, Tuple
import pandas as pd
import numpy as np
from src.utils.date_helpers import get_financial_year, get_financial_quarter, get_calendar_quarter

logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s")
logger = logging.getLogger(__name__)

class PaymentDataCleaner:
    def __init__(self, raw_data_dir: str, processed_data_dir: str):
        self.raw_data_dir = raw_data_dir
        self.processed_data_dir = processed_data_dir
        self.quality_metrics: Dict[str, Any] = {}
        os.makedirs(self.processed_data_dir, exist_ok=True)

    def load_raw_dataset(self, filename: str) -> pd.DataFrame:
        filepath = os.path.join(self.raw_data_dir, filename)
        if not os.path.exists(filepath):
            raise FileNotFoundError(f"Raw data file not found: {filepath}")
        df = pd.read_csv(filepath)
        logger.info(f"Loaded {filename} with shape {df.shape}")
        return df

    def validate_and_clean_monthly_df(self, df: pd.DataFrame, system_name: str) -> pd.DataFrame:
        """
        Cleans and enriches individual monthly payment system dataframes.
        """
        cleaned = df.copy()
        
        # 1. Date conversion
        cleaned['Date'] = pd.to_datetime(cleaned['Date'])
        
        # 2. Duplicate detection
        duplicates = cleaned.duplicated(subset=['Date', 'Payment_System']).sum()
        if duplicates > 0:
            logger.warning(f"Found {duplicates} duplicate entries in {system_name}. Dropping duplicates.")
            cleaned = cleaned.drop_duplicates(subset=['Date', 'Payment_System'], keep='first')
        
        # 3. Sort chronologically
        cleaned = cleaned.sort_values('Date').reset_index(drop=True)
        
        # 4. Check for missing periods in the date range
        min_date = cleaned['Date'].min()
        max_date = cleaned['Date'].max()
        expected_dates = pd.date_range(start=min_date, end=max_date, freq='MS')
        actual_dates = cleaned['Date'].unique()
        missing_dates = set(expected_dates) - set(actual_dates)
        
        # 5. Numerical validation
        assert (cleaned['Volume_Mn'] > 0).all(), f"Invalid non-positive volume found in {system_name}"
        assert (cleaned['Value_Cr'] > 0).all(), f"Invalid non-positive value found in {system_name}"
        
        # 6. Extract date attributes
        cleaned['Year'] = cleaned['Date'].dt.year
        cleaned['Month'] = cleaned['Date'].dt.month
        cleaned['Month_Name'] = cleaned['Date'].dt.strftime('%b')
        cleaned['Quarter'] = cleaned['Date'].apply(get_calendar_quarter)
        cleaned['Financial_Year'] = cleaned['Date'].apply(get_financial_year)
        cleaned['Financial_Quarter'] = cleaned['Date'].apply(get_financial_quarter)
        
        # 7. Standardize Average Transaction Value (ATV in INR)
        # Value in Cr = Value * 10^7 INR
        # Volume in Mn = Volume * 10^6 Transactions
        # ATV = (Value_Cr * 10^7) / (Volume_Mn * 10^6) = (Value_Cr / Volume_Mn) * 10
        cleaned['Average_Transaction_Value_INR'] = (cleaned['Value_Cr'] / cleaned['Volume_Mn']) * 10.0
        cleaned['Average_Transaction_Value_INR'] = cleaned['Average_Transaction_Value_INR'].round(2)
        
        # 8. Outlier identification (IQR method)
        vol_q1 = cleaned['Volume_Mn'].quantile(0.25)
        vol_q3 = cleaned['Volume_Mn'].quantile(0.75)
        vol_iqr = vol_q3 - vol_q1
        vol_outliers = cleaned[(cleaned['Volume_Mn'] < (vol_q1 - 1.5 * vol_iqr)) | (cleaned['Volume_Mn'] > (vol_q3 + 1.5 * vol_iqr))]
        
        self.quality_metrics[system_name] = {
            "record_count": len(cleaned),
            "date_range": f"{min_date.strftime('%Y-%m-%d')} to {max_date.strftime('%Y-%m-%d')}",
            "missing_months_count": len(missing_dates),
            "duplicates_removed": int(duplicates),
            "null_values": cleaned.isnull().sum().to_dict(),
            "volume_iqr_outliers_count": len(vol_outliers),
            "min_volume_mn": float(cleaned['Volume_Mn'].min()),
            "max_volume_mn": float(cleaned['Volume_Mn'].max()),
            "min_value_cr": float(cleaned['Value_Cr'].min()),
            "max_value_cr": float(cleaned['Value_Cr'].max()),
            "min_atv_inr": float(cleaned['Average_Transaction_Value_INR'].min()),
            "max_atv_inr": float(cleaned['Average_Transaction_Value_INR'].max())
        }
        
        return cleaned

    def clean_all_datasets(self) -> Tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame, pd.DataFrame, pd.DataFrame]:
        """
        Executes cleaning pipeline for all payment systems and generates unified fact table.
        """
        upi_raw = self.load_raw_dataset('npci_upi_monthly_raw.csv')
        imps_raw = self.load_raw_dataset('npci_imps_monthly_raw.csv')
        neft_raw = self.load_raw_dataset('rbi_neft_monthly_raw.csv')
        rtgs_raw = self.load_raw_dataset('rbi_rtgs_monthly_raw.csv')
        annual_raw = self.load_raw_dataset('rbi_payment_system_indicators_annual.csv')

        upi_clean = self.validate_and_clean_monthly_df(upi_raw, 'UPI')
        imps_clean = self.validate_and_clean_monthly_df(imps_raw, 'IMPS')
        neft_clean = self.validate_and_clean_monthly_df(neft_raw, 'NEFT')
        rtgs_clean = self.validate_and_clean_monthly_df(rtgs_raw, 'RTGS')

        # Combine into unified monthly fact dataset
        common_cols = [
            'Date', 'Year', 'Month', 'Month_Name', 'Quarter', 'Financial_Year', 'Financial_Quarter',
            'Payment_System', 'Volume_Mn', 'Value_Cr', 'Average_Transaction_Value_INR', 'Source'
        ]
        
        unified_df = pd.concat([
            upi_clean[common_cols],
            imps_clean[common_cols],
            neft_clean[common_cols],
            rtgs_clean[common_cols]
        ], ignore_index=True)

        unified_df['Reporting_Frequency'] = 'Monthly'
        unified_df = unified_df.sort_values(['Date', 'Payment_System']).reset_index(drop=True)

        # Save cleaned fact tables
        unified_path = os.path.join(self.processed_data_dir, 'digital_payments_monthly_clean.csv')
        unified_df.to_csv(unified_path, index=False)
        logger.info(f"Saved cleaned unified dataset to {unified_path} ({len(unified_df)} records)")

        # Save individual cleaned datasets
        upi_clean.to_csv(os.path.join(self.processed_data_dir, 'upi_monthly_clean.csv'), index=False)
        imps_clean.to_csv(os.path.join(self.processed_data_dir, 'imps_monthly_clean.csv'), index=False)
        neft_clean.to_csv(os.path.join(self.processed_data_dir, 'neft_monthly_clean.csv'), index=False)
        rtgs_clean.to_csv(os.path.join(self.processed_data_dir, 'rtgs_monthly_clean.csv'), index=False)
        
        # Clean annual dataset
        annual_clean = annual_raw.copy()
        annual_clean['Average_Transaction_Value_INR'] = (annual_clean['Value_Cr'] / annual_clean['Volume_Mn']) * 10.0
        annual_clean['Average_Transaction_Value_INR'] = annual_clean['Average_Transaction_Value_INR'].round(2)
        annual_clean.to_csv(os.path.join(self.processed_data_dir, 'annual_indicators_clean.csv'), index=False)

        return unified_df, upi_clean, imps_clean, neft_clean, rtgs_clean
