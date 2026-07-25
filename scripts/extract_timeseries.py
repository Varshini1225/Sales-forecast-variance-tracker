"""
Data Extraction & Train/Test Split Script
Pulls monthly time series data from financial_db.sqlite (Project 1) and splits into train/test sets.
"""

import os
import sqlite3
import pandas as pd

# Path to Project 1 SQLite database
DEFAULT_DB_PATH = os.path.abspath(
    os.path.join(os.path.dirname(__file__), "..", "..", "financial-reporting-pipeline", "financial_db.sqlite")
)
VIEWS_SQL_PATH = os.path.join(os.path.dirname(__file__), "..", "sql", "forecast_views.sql")

def execute_views_script(conn):
    """Ensures forecast views exist in SQLite database."""
    if os.path.exists(VIEWS_SQL_PATH):
        with open(VIEWS_SQL_PATH, 'r', encoding='utf-8') as f:
            sql_script = f.read()
        conn.executescript(sql_script)
        conn.commit()

def load_data(db_path=None):
    """
    Connects to database, runs views script, and extracts time series.
    Returns:
        tuple of (df_overall, df_region, df_category)
    """
    if db_path is None:
        db_path = DEFAULT_DB_PATH
        # Fallback to local directory if present
        if not os.path.exists(db_path):
            db_path = os.path.join(os.path.dirname(__file__), "..", "financial_db.sqlite")

    db_path = os.path.abspath(db_path)
    if not os.path.exists(db_path):
        raise FileNotFoundError(f"Database file not found at: {db_path}")

    conn = sqlite3.connect(db_path)
    execute_views_script(conn)

    df_overall = pd.read_sql_query("SELECT * FROM monthly_revenue_overall ORDER BY year_month ASC", conn)
    df_region = pd.read_sql_query("SELECT * FROM monthly_revenue_by_region ORDER BY year_month ASC, region_name ASC", conn)
    df_category = pd.read_sql_query("SELECT * FROM monthly_revenue_by_category ORDER BY year_month ASC, category ASC", conn)

    conn.close()
    return df_overall, df_region, df_category

def split_train_test(df, time_col='year_month', holdout_months=3):
    """
    Splits DataFrame into historical (train) and actual holdout (test) sets.
    """
    unique_months = sorted(df[time_col].unique())
    if len(unique_months) <= holdout_months:
        raise ValueError("Not enough time periods to hold out test set.")
    
    train_months = unique_months[:-holdout_months]
    test_months = unique_months[-holdout_months:]

    df_train = df[df[time_col].isin(train_months)].copy()
    df_test = df[df[time_col].isin(test_months)].copy()

    return df_train, df_test, train_months, test_months

if __name__ == '__main__':
    df_o, df_r, df_c = load_data()
    tr_o, te_o, tr_m, te_m = split_train_test(df_o)
    print(f"Data loaded successfully. Total months: {len(df_o['year_month'].unique())}")
    print(f"Train months count: {len(tr_m)} ({tr_m[0]} to {tr_m[-1]})")
    print(f"Test months count: {len(te_m)} ({te_m[0]} to {te_m[-1]})")
