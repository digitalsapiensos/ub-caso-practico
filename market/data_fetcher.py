"""Fetch historical crypto price data from CoinGecko API."""

import requests
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
from config import CRYPTO_SYMBOLS, CRYPTO_LABELS, HISTORY_DAYS


def fetch_historical_prices(days: int = HISTORY_DAYS) -> dict[str, pd.DataFrame]:
    """Fetch historical OHLC data for configured crypto assets."""
    all_data = {}

    for symbol in CRYPTO_SYMBOLS:
        try:
            url = f"https://api.coingecko.com/api/v3/coins/{symbol}/market_chart"
            params = {"vs_currency": "usd", "days": days}
            resp = requests.get(url, params=params, timeout=10)
            resp.raise_for_status()
            data = resp.json()

            prices = data.get("prices", [])
            volumes = data.get("total_volumes", [])

            df = pd.DataFrame(prices, columns=["timestamp", "price"])
            df["timestamp"] = pd.to_datetime(df["timestamp"], unit="ms")
            df["date"] = df["timestamp"].dt.date

            if volumes:
                vol_df = pd.DataFrame(volumes, columns=["timestamp", "volume"])
                df["volume"] = vol_df["volume"].values[: len(df)]
            else:
                df["volume"] = 0

            # Calculate indicators
            df["returns"] = df["price"].pct_change()
            df["volatility_7d"] = df["returns"].rolling(7).std() * np.sqrt(365)
            df["sma_7"] = df["price"].rolling(7).mean()
            df["sma_30"] = df["price"].rolling(30).mean()
            df["rsi"] = _compute_rsi(df["price"])

            # Trend
            df["trend"] = np.where(df["sma_7"] > df["sma_30"], "bullish", "bearish")

            df = df.dropna().reset_index(drop=True)
            label = CRYPTO_LABELS.get(symbol, symbol.upper())
            all_data[label] = df

        except Exception as e:
            print(f"Warning: Could not fetch {symbol}: {e}")
            all_data[CRYPTO_LABELS.get(symbol, symbol.upper())] = _generate_synthetic(symbol, days)

    return all_data


def _compute_rsi(prices: pd.Series, period: int = 14) -> pd.Series:
    delta = prices.diff()
    gain = delta.where(delta > 0, 0).rolling(window=period).mean()
    loss = (-delta.where(delta < 0, 0)).rolling(window=period).mean()
    rs = gain / loss.replace(0, np.nan)
    return 100 - (100 / (1 + rs))


def _generate_synthetic(symbol: str, days: int) -> pd.DataFrame:
    """Fallback: generate synthetic price data."""
    base_prices = {"bitcoin": 45000, "ethereum": 2500, "solana": 100}
    base = base_prices.get(symbol, 1000)

    dates = pd.date_range(end=datetime.now(), periods=days, freq="D")
    returns = np.random.normal(0.001, 0.03, days)
    prices = base * np.exp(np.cumsum(returns))

    df = pd.DataFrame({
        "timestamp": dates,
        "date": dates.date,
        "price": prices,
        "volume": np.random.uniform(1e8, 5e9, days),
        "returns": returns,
    })
    df["volatility_7d"] = df["returns"].rolling(7).std() * np.sqrt(365)
    df["sma_7"] = df["price"].rolling(7).mean()
    df["sma_30"] = df["price"].rolling(30).mean()
    df["rsi"] = _compute_rsi(df["price"])
    df["trend"] = np.where(df["sma_7"] > df["sma_30"], "bullish", "bearish")
    return df.dropna().reset_index(drop=True)


def get_market_snapshot(data: dict[str, pd.DataFrame], step: int) -> dict:
    """Get market state at a specific simulation step."""
    snapshot = {}
    for symbol, df in data.items():
        idx = min(step, len(df) - 1)
        row = df.iloc[idx]
        snapshot[symbol] = {
            "price": round(row["price"], 2),
            "returns_1d": round(row["returns"] * 100, 2),
            "volatility_7d": round(row.get("volatility_7d", 0) * 100, 2),
            "rsi": round(row.get("rsi", 50), 1),
            "trend": row.get("trend", "neutral"),
            "sma_7": round(row.get("sma_7", row["price"]), 2),
            "sma_30": round(row.get("sma_30", row["price"]), 2),
            "volume": round(row.get("volume", 0), 0),
            "date": str(row["date"]),
        }
    return snapshot
