"""
Unit Tests for Financial Feature Engineering and Transformations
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
    df = pd.read_csv(path)
    df['Date'] = pd.to_datetime(df['Date'])
    return df

def test_average_transaction_value_calculation(fact_df):
    # ATV = (Value_Cr * 10^7) / (Volume_Mn * 10^6) = (Value_Cr / Volume_Mn) * 10
    expected_atv = (fact_df['Value_Cr'] / fact_df['Volume_Mn']) * 10.0
    actual_atv = fact_df['Average_Transaction_Value_INR']
    np.testing.assert_allclose(actual_atv, expected_atv, rtol=1e-2, err_msg="ATV calculation discrepancy")

def test_market_share_sum_to_100_percent(fact_df):
    # Each month's volume and value share across all systems must sum to 100% (+/- 0.2% rounding tolerance)
    for date, group in fact_df.groupby('Date'):
        vol_share_sum = group['Market_Share_Volume_Pct'].sum()
        val_share_sum = group['Market_Share_Value_Pct'].sum()
        assert np.isclose(vol_share_sum, 100.0, atol=0.2), f"Volume share sum != 100% on {date}: {vol_share_sum}"
        assert np.isclose(val_share_sum, 100.0, atol=0.2), f"Value share sum != 100% on {date}: {val_share_sum}"

def test_mom_growth_logic(fact_df):
    upi_df = fact_df[fact_df['Payment_System'] == 'UPI'].sort_values('Date').reset_index(drop=True)
    # Check month 1 vs month 0
    vol_0 = upi_df.loc[0, 'Volume_Mn']
    vol_1 = upi_df.loc[1, 'Volume_Mn']
    expected_mom = ((vol_1 - vol_0) / vol_0) * 100.0
    actual_mom = upi_df.loc[1, 'MoM_Volume_Growth_Pct']
    np.testing.assert_almost_equal(actual_mom, round(expected_mom, 2), decimal=1)
