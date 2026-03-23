import io
import base64
from dataclasses import dataclass
from datetime import timedelta
from typing import Dict, List, Tuple
import numpy as np
import pandas as pd
import yfinance as yf
from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import mean_absolute_error, mean_squared_error
from sklearn.linear_model import LinearRegression
import math
import matplotlib.pyplot as plt





@dataclass
class ModelError(Exception):
    message: str
    def __str__(self):
        return self.message

def _fetch_prices(ticker: str, period: str = "5y") -> pd.DataFrame:
    try:
        df = yf.download(ticker, period=period, auto_adjust=True, progress=False)
    except Exception as e:
        raise ModelError(f"yfinance error: {e}")
    if df is None or df.empty:
        raise ModelError("No data returned. Ticker may be invalid or rate limited.")
    df = df[['Close']].copy()
    df.index = pd.to_datetime(df.index)
    df = df.sort_index()
    return df

def _make_features(df: pd.DataFrame) -> pd.DataFrame:
    out = df.copy()
    out['lag1'] = out['Close'].shift(1)
    out['lag2'] = out['Close'].shift(2)
    out['lag3'] = out['Close'].shift(3)
    out['ma5'] = out['Close'].rolling(5).mean()
    out['ma10'] = out['Close'].rolling(10).mean()
    out['std5'] = out['Close'].rolling(5).std()
    out = out.dropna()
    return out

def _split_train_valid(X: pd.DataFrame, y: pd.Series, valid_frac: float = 0.2) -> Tuple:
    n = len(X)
    n_valid = max(1, int(n * valid_frac))
    X_train, y_train = X.iloc[:-n_valid], y.iloc[:-n_valid]
    X_valid, y_valid = X.iloc[-n_valid:], y.iloc[-n_valid:]
    return X_train, X_valid, y_train, y_valid

def _fit_model(X_train: pd.DataFrame, y_train: pd.Series) -> RandomForestRegressor:
    model = RandomForestRegressor(
        n_estimators=300,
        random_state=42,
        n_jobs=-1,
        max_depth=None,
        min_samples_leaf=2
    )
    model.fit(X_train, y_train)
    return model

def _metrics(y_true: np.ndarray, y_pred: np.ndarray) -> Dict[str, float]:
    mae = float(mean_absolute_error(y_true, y_pred))
    rmse = float(np.sqrt(mean_squared_error(y_true, y_pred)))
    return {"mae": mae, "rmse": rmse}

def _plot_history_and_forecast(hist: pd.DataFrame, forecast: List[Dict]) -> str:
    import matplotlib.pyplot as plt

    fig = plt.figure(figsize=(10, 5))
    plt.plot(hist.index, hist['Close'])
    if forecast:
        f_dates = [pd.to_datetime(r['date']) for r in forecast]
        f_vals = [r['prediction'] for r in forecast]
        plt.plot(f_dates, f_vals)
    plt.title('Historical Close & Forecast')
    plt.xlabel('Date')
    plt.ylabel('Price')
    plt.tight_layout()
    buf = io.BytesIO()
    fig.savefig(buf, format="png", dpi=150)
    plt.close(fig)
    buf.seek(0)
    return base64.b64encode(buf.read()).decode('utf-8')

def _recursive_forecast(df: pd.DataFrame, model: RandomForestRegressor, horizon: int) -> List[Dict]:
    # We'll maintain a rolling window of the last values to compute features.
    hist = df.copy()
    last_date = hist.index[-1]
    results = []

    # Use last rows to seed lags/MAs
    work = hist[['Close']].copy()

    for step in range(1, horizon + 1):
        # Build features for the "next" day based on current work frame
        temp = work.copy()
        temp['lag1'] = temp['Close'].shift(1)
        temp['lag2'] = temp['Close'].shift(2)
        temp['lag3'] = temp['Close'].shift(3)
        temp['ma5'] = temp['Close'].rolling(5).mean()
        temp['ma10'] = temp['Close'].rolling(10).mean()
        temp['std5'] = temp['Close'].rolling(5).std()
        temp = temp.dropna()
        if temp.empty:
            # If we don't have enough history, fall back to last close
            next_price = float(work['Close'].iloc[-1])
        else:
            X_next = temp[['lag1','lag2','lag3','ma5','ma10','std5']].iloc[[-1]]
            next_price = float(model.predict(X_next)[0])

        next_date = last_date + timedelta(days=step)
        # Skip weekends: move to next weekday
        while next_date.weekday() >= 5:  # 5=Sat, 6=Sun
            next_date += timedelta(days=1)

        results.append({"date": next_date.date().isoformat(), "prediction": next_price})
        # Append predicted value as if it were the next observed close
        work.loc[next_date] = {'Close': next_price}

    return results




def train_and_forecast(ticker, horizon=7, period="1y"):
    # Download stock data
    df = yf.download(ticker, period=period)
    if df.empty:
        return {"warning": f"No data found for {ticker}"}

    df = df.reset_index()
    df['Date_Ordinal'] = df['Date'].map(lambda x: x.toordinal())

    # Train model
    X = df[['Date_Ordinal']].values
    y = df['Close'].values
    model = LinearRegression()
    model.fit(X, y)

    # Forecast future dates
    last_date = df['Date'].iloc[-1]
    future_dates = [last_date + pd.Timedelta(days=i) for i in range(1, horizon+1)]
    future_ordinals = np.array([d.toordinal() for d in future_dates]).reshape(-1, 1)
    predictions = model.predict(future_ordinals)

    # Metrics
    y_pred_train = model.predict(X)
    mae = mean_absolute_error(y, y_pred_train)
    mse = mean_squared_error(y, y_pred_train)
    rmse = float(np.sqrt(mse))

    forecast = [
        {"date": str(future_dates[i].date()), "prediction": float(predictions[i])}
        for i in range(len(future_dates))
    ]

    # === Plot ===
    plt.figure(figsize=(10, 5))
    plt.plot(df['Date'], df['Close'], label="Actual Close", color="blue")
    plt.plot(future_dates, predictions, label="Forecast", color="red", linestyle="--")
    plt.xlabel("Date")
    plt.ylabel("Price")
    plt.title(f"{ticker} Stock Forecast ({horizon} days)")
    plt.legend()

    buf = io.BytesIO()
    plt.savefig(buf, format="png")
    buf.seek(0)
    plot_base64 = base64.b64encode(buf.read()).decode("utf-8")
    plt.close()

    return {
        "forecast": forecast,
        "metrics": {"mae": mae, "rmse": rmse},
        "plot_base64": plot_base64
    }


