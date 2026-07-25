"""
Forecasting Engine Module
Implements 3-Month Moving Average and Linear Trend forecasting methods,
calculates MAPE error, and selects the primary forecast model.
"""

import numpy as np
import pandas as pd

def moving_average_forecast(historical_values, steps=3, window=3):
    """
    Computes a 3-month Moving Average forecast for 'steps' periods ahead.
    Uses the average of the last 'window' historical data points.
    """
    values = np.array(historical_values, dtype=float)
    if len(values) < window:
        raise ValueError(f"Historical series length ({len(values)}) is less than window ({window}).")
    
    last_window_avg = np.mean(values[-window:])
    return np.full(steps, last_window_avg)

def linear_trend_forecast(historical_values, steps=3):
    """
    Fits a linear trend (degree-1 polynomial via numpy.polyfit) on historical index x=0..N-1
    and projects values for x=N..N+steps-1.
    """
    values = np.array(historical_values, dtype=float)
    n = len(values)
    x = np.arange(n)
    
    # Fit linear polynomial: y = slope * x + intercept
    slope, intercept = np.polyfit(x, values, 1)
    
    x_future = np.arange(n, n + steps)
    forecast_values = slope * x_future + intercept
    return forecast_values

def calculate_mape(actual_values, forecast_values):
    """
    Calculates Mean Absolute Percentage Error (MAPE).
    Returns value as a decimal fraction (e.g., 0.055 for 5.5%).
    """
    actual = np.array(actual_values, dtype=float)
    forecast = np.array(forecast_values, dtype=float)
    
    # Prevent division by zero
    mask = actual != 0
    if not np.any(mask):
        return 0.0
    
    mape = np.mean(np.abs((actual[mask] - forecast[mask]) / actual[mask]))
    return float(mape)

def evaluate_and_select_forecast(historical_df, holdout_df, group_cols=None, value_col='net_revenue', time_col='year_month'):
    """
    Evaluates Moving Average and Linear Trend methods on holdout test set.
    Returns:
        dict containing forecasts, model comparisons, and selected primary forecasts.
    """
    holdout_months = sorted(holdout_df[time_col].unique())
    steps = len(holdout_months)

    if group_cols is None:
        # Overall time series
        hist_vals = historical_df.sort_values(time_col)[value_col].values
        actual_vals = holdout_df.sort_values(time_col)[value_col].values

        ma_fc = moving_average_forecast(hist_vals, steps=steps, window=3)
        lt_fc = linear_trend_forecast(hist_vals, steps=steps)

        ma_mape = calculate_mape(actual_vals, ma_fc)
        lt_mape = calculate_mape(actual_vals, lt_fc)

        best_method = 'Linear Trend' if lt_mape <= ma_mape else 'Moving Average'
        primary_fc = lt_fc if best_method == 'Linear Trend' else ma_fc

        results = []
        for i, month in enumerate(holdout_months):
            results.append({
                'year_month': month,
                'actual': actual_vals[i],
                'ma_forecast': ma_fc[i],
                'lt_forecast': lt_fc[i],
                'primary_forecast': primary_fc[i],
                'primary_method': best_method
            })

        summary = {
            'best_method': best_method,
            'ma_mape': ma_mape,
            'lt_mape': lt_mape,
            'primary_mape': min(ma_mape, lt_mape)
        }
        return pd.DataFrame(results), summary
    else:
        # Grouped time series (e.g. by region or category)
        group_results = []
        summary_list = []

        groups = historical_df[group_cols].drop_duplicates().values.flatten()
        for g in groups:
            hist_g = historical_df[historical_df[group_cols] == g].sort_values(time_col)
            hold_g = holdout_df[holdout_df[group_cols] == g].sort_values(time_col)

            hist_vals = hist_g[value_col].values
            actual_vals = hold_g[value_col].values

            ma_fc = moving_average_forecast(hist_vals, steps=steps, window=3)
            lt_fc = linear_trend_forecast(hist_vals, steps=steps)

            ma_mape = calculate_mape(actual_vals, ma_fc)
            lt_mape = calculate_mape(actual_vals, lt_fc)

            best_method = 'Linear Trend' if lt_mape <= ma_mape else 'Moving Average'
            primary_fc = lt_fc if best_method == 'Linear Trend' else ma_fc

            summary_list.append({
                group_cols: g,
                'best_method': best_method,
                'ma_mape': ma_mape,
                'lt_mape': lt_mape,
                'primary_mape': min(ma_mape, lt_mape)
            })

            for i, month in enumerate(holdout_months):
                act_v = actual_vals[i] if i < len(actual_vals) else 0.0
                group_results.append({
                    group_cols: g,
                    'year_month': month,
                    'actual': act_v,
                    'ma_forecast': ma_fc[i],
                    'lt_forecast': lt_fc[i],
                    'primary_forecast': primary_fc[i],
                    'primary_method': best_method
                })

        return pd.DataFrame(group_results), pd.DataFrame(summary_list)
