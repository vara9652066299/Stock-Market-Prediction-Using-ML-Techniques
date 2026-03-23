# Stock Prediction (Django + ML) — Starter Project

A clean starter to build a stock price prediction web app using **Django** and **scikit-learn** with data from **yfinance**.

## Quick Start

```bash
# 1) Create & activate a virtualenv (recommended)
python -m venv .venv
# Windows: .venv\Scripts\activate
# Mac/Linux:
source .venv/bin/activate

# 2) Install requirements
pip install -r requirements.txt

# 3) Run database migrations
python manage.py migrate

# 4) Start the dev server
python manage.py runserver 0.0.0.0:8000
```

Now open: http://127.0.0.1:8000

Type a ticker (e.g., `AAPL`, `MSFT`, `RELIANCE.NS`) and horizon (days ahead, default 7).
The app will fetch recent price data, train a small model, evaluate it on the latest portion,
and generate a **multi-day forecast** plus a chart.

> Note: This is a **teaching** starter. For production, add caching, async tasks, stronger backtesting, and robust error handling.

## Project Structure

```
stockpred_starter/
├─ manage.py
├─ requirements.txt
├─ README.md
├─ stockpred/                 # Django project
│  ├─ __init__.py
│  ├─ settings.py
│  ├─ urls.py
│  └─ wsgi.py
└─ core/                      # App with views/templates
   ├─ __init__.py
   ├─ apps.py
   ├─ urls.py
   ├─ forms.py
   ├─ views.py
   ├─ utils/
   │  ├─ __init__.py
   │  └─ model.py            # ML logic (train + forecast)
   └─ templates/
      ├─ base.html
      ├─ index.html
      └─ results.html
```

## Notes

- Uses a simple **RandomForestRegressor** on lag features + moving averages.
- Implements **walk-forward style split** (last 20% as validation) and reports MAE & RMSE.
- Forecast is produced **recursively** for N days, starting from the last known date.
- Chart is encoded as Base64 and embedded directly in the HTML (no static setup needed).
- If `yfinance` rate limits or a ticker is invalid, you'll see a warning message on the page.

## CLI Training (optional)

You can also run the ML pipeline from the command line to print metrics:

```bash
python -m core.utils.model --ticker AAPL --horizon 7 --period 5y
```

## Common Tickers (India + US)

- India (NSE): append `.NS` (e.g., `RELIANCE.NS`, `TCS.NS`, `HDFCBANK.NS`)
- US: `AAPL`, `MSFT`, `GOOGL`, `AMZN`, `TSLA`, etc.

---

Happy building! 🚀
