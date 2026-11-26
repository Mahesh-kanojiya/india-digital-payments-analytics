"""
Unit Tests for Data Cleaning and Schema Validation
"""

import os
import pytest
import pandas as pd
import numpy as np

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PROCESSED_DATA_DIR = os.path.join(PROJECT_ROOT, 'data', 'processed')

@pytest.fixture(scope="module")
def fact_df():
    path = os.path.join(PROCESSED_DATA_DIR, 'fact_digital_payments_monthly.csv')
    assert os.path.exists(path), f"Fact table not found at {path}"
    df = pd.read_csv(path)
    df['Date'] = pd.to_datetime(df['Date'])
    return df

def test_no_null_values(fact_df):
    required_cols = ['Date', 'Year', 'Month', 'Payment_System', 'Volume_Mn', 'Value_Cr', 'Average_Transaction_Value_INR']
    for col in required_cols:
        assert fact_df[col].isnull().sum() == 0, f"Null values found in {col}"

def test_strictly_positive_metrics(fact_df):
    assert (fact_df['Volume_Mn'] > 0).all(), "Non-positive transaction volume detected"
    assert (fact_df['Value_Cr'] > 0).all(), "Non-positive transaction value detected"
    assert (fact_df['Average_Transaction_Value_INR'] > 0).all(), "Non-positive ticket size detected"

def test_expected_payment_systems(fact_df):
    expected_systems = {'UPI', 'IMPS', 'NEFT', 'RTGS'}
    actual_systems = set(fact_df['Payment_System'].unique())
    assert actual_systems == expected_systems, f"Unexpected payment systems: {actual_systems}"

def test_date_continuity(fact_df):
    for system, group in fact_df.groupby('Payment_System'):
        group = group.sort_values('Date')
        min_date = group['Date'].min()
        max_date = group['Date'].max()
        expected_range = pd.date_range(min_date, max_date, freq='MS')
        assert len(group) == len(expected_range), f"Missing monthly periods detected in {system}"

def test_no_duplicate_records(fact_df):
    duplicates = fact_df.duplicated(subset=['Date', 'Payment_System']).sum()
    assert duplicates == 0, f"Found {duplicates} duplicate entries in fact table"
