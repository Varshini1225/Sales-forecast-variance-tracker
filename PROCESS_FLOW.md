# Process Flow Diagram — Sales Forecast & Variance Tracker

```mermaid
flowchart TD
    subgraph Data_Layer ["1. SQLITE RELATIONAL DATABASE LAYER"]
        A1["Project 1 SQLite DB<br/>(financial_db.sqlite)"]
        A2["forecast_views.sql:<br/>- monthly_revenue_overall<br/>- monthly_revenue_by_region<br/>- monthly_revenue_by_category"]
    end

    subgraph Extraction_Layer ["2. DATA EXTRACTION & TRAIN/TEST SPLIT"]
        B1["extract_timeseries.py:<br/>Extracts 48-month SQL time series into pandas"]
        B2["Holdout Train/Test Split:<br/>- Train: 45 Months (2014-01 to 2017-09)<br/>- Test/Actuals: 3 Months (2017-10 to 2017-12)"]
    end

    subgraph Forecast_Engine ["3. PYTHON FORECASTING ENGINE (pandas & numpy)"]
        C1["Method 1: 3-Month Moving Average<br/>(Rolling window projected forward)"]
        C2["Method 2: Linear Trend<br/>(numpy.polyfit degree-1 fit)"]
        C3["Error Evaluation (calculate_mape):<br/>Compares MA MAPE vs Linear Trend MAPE on Test Set"]
        C4["Primary Model Selection:<br/>Selects model with lower MAPE (Moving Average: 29.1%)"]
    end

    subgraph Variance_Engine ["4. VARIANCE ANALYSIS & OUTLIER FLAGGING"]
        D1["variance_analysis.py:<br/>Variance % = (Actual - Forecast) / Forecast"]
        D2["Outlier Threshold Flagging:<br/>|Variance %| > 10% -> 'Investigate'<br/>Else -> 'On Track'"]
        D3["Surprise Ranking & CSV Exports:<br/>- variance_report.csv<br/>- variance_by_region.csv<br/>- variance_by_category.csv"]
    end

    subgraph Dashboard_Layer ["5. EXCEL DASHBOARD GENERATOR (openpyxl)"]
        E1["build_dashboard.py & Sales_Forecast_Variance_Dashboard.xlsx"]
        E2["Sheet 1: Executive Summary<br/>(KPI Cards, Model Accuracy, Executive Insights)"]
        E3["Sheet 2: Forecast vs Actual<br/>(Data Table & Embedded Line Chart)"]
        E4["Sheet 3: Variance Report<br/>(Soft Red/Green Conditional Formatting)"]
        E5["Sheet 4: Regional & Category Breakdown<br/>(Dimensional Tables & Column Bar Charts)"]
    end

    %% Flow Connections
    A1 -->|Executes Views| A2
    A2 -->|sqlite3 query| B1
    B1 --> B2
    B2 --> C1 & C2
    C1 & C2 --> C3
    C3 --> C4
    C4 --> D1
    D1 --> D2
    D2 --> D3
    D3 -->|openpyxl Data Binding| E1
    E1 --> E2 & E3 & E4 & E5
```

---

## Detailed Pipeline Architecture

| Stage | Technology | Responsibilities | Key Deliverables |
| :--- | :--- | :--- | :--- |
| **1. Database Layer** | SQLite, ANSI SQL | 48-month transactional history & aggregation views | `../financial-reporting-pipeline/financial_db.sqlite`, `sql/forecast_views.sql` |
| **2. Time Series Extraction** | Python 3, Pandas | Time series extraction and 3-month holdout train/test split | `scripts/extract_timeseries.py` |
| **3. Forecasting Engine** | Python 3, NumPy | Fitting 3-Month Moving Average & Linear Trend models, calculating MAPE | `scripts/forecast.py` |
| **4. Variance Analysis** | Python 3, Pandas | Dollar & percentage variance calculation, >10% outlier flagging, surprise ranking | `scripts/variance_analysis.py`, `variance_report.csv` |
| **5. Excel Dashboard** | Openpyxl | Executive KPI cards, line & bar charts, conditional formatting alert cells | `scripts/build_dashboard.py`, `Sales_Forecast_Variance_Dashboard.xlsx` |
| **6. Orchestrator** | Python 3 | End-to-end single entrypoint execution runner | `run_forecast_tracker.py` |
