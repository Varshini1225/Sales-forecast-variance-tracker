# Sales Forecast & Variance Tracker (Project 2)

A production-grade Python & SQLite predictive analytics and forecast variance pipeline. Integrates transactional SQL data extraction from Project 1 (`financial_db.sqlite`), time series forecasting (3-Month Moving Average vs Linear Trend), outlier threshold flagging, and automated openpyxl Excel dashboard generation.

---

## 🌟 Interview Narrative & Value Proposition

> *"I extended my financial data capabilities by building a standalone sales forecasting and variance analysis pipeline in Python. By pulling 48 months of historical revenue data from my relational SQLite database, I evaluated two forecasting methods (3-Month Moving Average vs Linear Trend) on a 3-month holdout set, established a 10% outlier variance alert system, and delivered a 4-tab executive Excel dashboard complete with dynamic charts and conditional formatting."*

---

## 📊 Forecasting Model Performance Comparison

| Model | Method Details | Overall Q4 MAPE | Selection Status |
| :--- | :--- | :---: | :---: |
| **3-Month Moving Average** | Rolling 3-month average projected forward | **29.1%** | 🏆 **Primary Model Selected** |
| **Linear Trend** | `numpy.polyfit` degree-1 polynomial fit | **33.7%** | Secondary / Comparison |

---

## 🏗️ Architecture & Component Breakdown

```
sales-forecast-variance-tracker/
├── Sales_Forecast_Variance_Dashboard.xlsx# 4-Tab Executive Excel Dashboard
├── variance_report.csv                   # Overall monthly variance & flags
├── variance_by_region.csv                # Regional variance breakdown
├── variance_by_category.csv              # Category variance breakdown
├── run_forecast_tracker.py               # Master 1-click execution script
├── sql/
│   └── forecast_views.sql                # Monthly time series aggregation views
├── scripts/
│   ├── extract_timeseries.py             # SQL data extraction & train/test split
│   ├── forecast.py                       # MA & Linear Trend engine + MAPE calculation
│   ├── variance_analysis.py              # Dollar/percentage variance & flagger (>10%)
│   └── build_dashboard.py                # openpyxl Excel dashboard builder
└── docs / root
    ├── PROCESS_FLOW.md                   # Architecture flowchart (Mermaid)
    ├── INSIGHTS.md                       # Strategic leadership recommendations
    └── README.md                         # Project documentation & interview narrative
```

---

## 🚀 Quick Start & Installation

### Prerequisites
- Python 3.8+
- Required packages: `pandas`, `numpy`, `openpyxl`

```bash
pip install pandas numpy openpyxl
```

### Running the Pipeline
Run the master orchestration script from the project root:

```bash
python run_forecast_tracker.py
```

### Expected Output
1. Connects to `financial_db.sqlite` from Project 1 and executes `forecast_views.sql`.
2. Splits historical data (2014-01 to 2017-09) and holdout test set (2017-10 to 2017-12).
3. Trains Moving Average & Linear Trend models, prints MAPE comparison.
4. Generates `variance_report.csv`, `variance_by_region.csv`, `variance_by_category.csv`.
5. Builds formatted `Sales_Forecast_Variance_Dashboard.xlsx`.
