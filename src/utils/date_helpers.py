"""
Date and Fiscal Year Helper Utilities for Indian Financial Accounting.
Indian Financial Year runs from April 1 to March 31.
"""

from datetime import datetime
import pandas as pd

def get_financial_year(date: pd.Timestamp) -> str:
    """
    Returns the Indian Financial Year string, e.g., 'FY 2023-24' for 2023-05-01.
    """
    year = date.year
    month = date.month
    if month >= 4:
        start_year = year
        end_year = (year + 1) % 100
        return f"FY {start_year}-{end_year:02d}"
    else:
        start_year = year - 1
        end_year = year % 100
        return f"FY {start_year}-{end_year:02d}"

def get_financial_quarter(date: pd.Timestamp) -> str:
    """
    Returns the Indian Fiscal Quarter:
    Q1: Apr - Jun
    Q2: Jul - Sep
    Q3: Oct - Dec
    Q4: Jan - Mar
    """
    month = date.month
    if 4 <= month <= 6:
        return "FY-Q1"
    elif 7 <= month <= 9:
        return "FY-Q2"
    elif 10 <= month <= 12:
        return "FY-Q3"
    else:
        return "FY-Q4"

def get_calendar_quarter(date: pd.Timestamp) -> str:
    """
    Returns calendar quarter Q1, Q2, Q3, Q4.
    """
    quarter = (date.month - 1) // 3 + 1
    return f"Q{quarter}"
