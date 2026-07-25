"""
Variance Analysis Module
Calculates variance percentage, flags outliers (>10%), ranks by surprise,
and saves variance report CSVs.
"""

import os
import pandas as pd
import numpy as np

OUTPUT_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))

def calculate_variance(df, forecast_col='primary_forecast', actual_col='actual', threshold=0.10):
    """
    Calculates variance metrics and assigns status flags.
    Variance % = (Actual - Forecast) / Forecast
    Flag = "Investigate" if |Variance %| > threshold, else "On Track"
    """
    df = df.copy()
    
    # Avoid division by zero
    fc_non_zero = np.where(df[forecast_col] == 0, 1.0, df[forecast_col])
    
    df['dollar_variance'] = df[actual_col] - df[forecast_col]
    df['variance_pct'] = df['dollar_variance'] / fc_non_zero
    df['abs_variance_pct'] = df['variance_pct'].abs()
    
    df['status_flag'] = np.where(df['abs_variance_pct'] > threshold, 'Investigate', 'On Track')
    
    # Sort by absolute variance percentage descending
    df = df.sort_values(by='abs_variance_pct', ascending=False).reset_index(drop=True)
    return df

def generate_variance_reports(overall_df, region_df, category_df, output_dir=OUTPUT_DIR):
    """
    Processes overall, region, and category forecast DataFrames, applies variance analysis,
    and writes out CSV reports.
    """
    os.makedirs(output_dir, exist_ok=True)
    
    var_overall = calculate_variance(overall_df)
    var_region = calculate_variance(region_df)
    var_category = calculate_variance(category_df)
    
    csv_overall_path = os.path.join(output_dir, 'variance_report.csv')
    csv_region_path = os.path.join(output_dir, 'variance_by_region.csv')
    csv_category_path = os.path.join(output_dir, 'variance_by_category.csv')
    
    var_overall.to_csv(csv_overall_path, index=False)
    var_region.to_csv(csv_region_path, index=False)
    var_category.to_csv(csv_category_path, index=False)
    
    print(f"Variance reports generated:\n - {csv_overall_path}\n - {csv_region_path}\n - {csv_category_path}")
    
    return var_overall, var_region, var_category

if __name__ == '__main__':
    from extract_timeseries import load_data, split_train_test
    from forecast import evaluate_and_select_forecast

    df_o, df_r, df_c = load_data()
    tr_o, te_o, _, _ = split_train_test(df_o)
    tr_r, te_r, _, _ = split_train_test(df_r)
    tr_c, te_c, _, _ = split_train_test(df_c)

    res_o, sum_o = evaluate_and_select_forecast(tr_o, te_o)
    res_r, sum_r = evaluate_and_select_forecast(tr_r, te_r, group_cols='region_name')
    res_c, sum_c = evaluate_and_select_forecast(tr_c, te_c, group_cols='category')

    var_o, var_r, var_c = generate_variance_reports(res_o, res_r, res_c)
