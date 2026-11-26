"""
Integration Tests for PostgreSQL / SQL Metric Validation
"""

import os
import pytest
import duckdb
import pandas as pd
import numpy as np

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PROCESSED_DATA_DIR = os.path.join(PROJECT_ROOT, 'data', 'processed')

@pytest.fixture(scope="module")
def sql_con():
    con = duckdb.connect(database=':memory:')
    fact_path = os.path.join(PROCESSED_DATA_DIR, 'fact_digital_payments_monthly.csv').replace('\\', '/')
    con.execute(f"CREATE TABLE fact_payments AS SELECT * FROM read_csv_auto('{fact_path}')")
    con.execute("ALTER TABLE fact_payments ALTER Date TYPE DATE")
    return con

def test_sql_vs_python_total_volume(sql_con):
    fact_df = pd.read_csv(os.path.join(PROCESSED_DATA_DIR, 'fact_digital_payments_monthly.csv'))
    py_total = fact_df[fact_df['Payment_System'] == 'UPI']['Volume_Mn'].sum()

    sql_res = sql_con.execute("SELECT SUM(Volume_Mn) FROM fact_payments WHERE Payment_System = 'UPI'").fetchone()[0]
    np.testing.assert_allclose(sql_res, py_total, rtol=1e-5, err_msg="SQL vs Python Total Volume mismatch")

def test_sql_vs_python_total_value(sql_con):
    fact_df = pd.read_csv(os.path.join(PROCESSED_DATA_DIR, 'fact_digital_payments_monthly.csv'))
    py_total = fact_df[fact_df['Payment_System'] == 'UPI']['Value_Cr'].sum()

    sql_res = sql_con.execute("SELECT SUM(Value_Cr) FROM fact_payments WHERE Payment_System = 'UPI'").fetchone()[0]
    np.testing.assert_allclose(sql_res, py_total, rtol=1e-5, err_msg="SQL vs Python Total Value mismatch")

def test_sql_window_lag_consistency(sql_con):
    # Verify that LAG(12) matches 12-month prior observation
    query = """
    SELECT 
        Date,
        Volume_Mn,
        LAG(Volume_Mn, 12) OVER (ORDER BY Date) AS Lag12_Volume
    FROM fact_payments
    WHERE Payment_System = 'UPI'
    ORDER BY Date
    """
    res_df = sql_con.execute(query).fetchdf()
    # Check 13th row (index 12) corresponds to 1st row (index 0)
    assert res_df.loc[12, 'Lag12_Volume'] == res_df.loc[0, 'Volume_Mn'], "LAG(12) window offset mismatch"
