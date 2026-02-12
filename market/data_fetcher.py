"""Fetch historical crypto price data from CoinGecko API."""

import requests
import pandas as pd
import numpy as np
from datetime import datetime
from config import CRYPTO_SYMBOLS, CRYPTO_LABELS, HISTORY_DAYS, CONTEXT_WINDOW_DAYS


def fetch_historical_prices(days: int = HISTORY_DAYS) -> dict[str, pd.DataFrame]:
    """
    Fetch historical daily OHLCV data for configured crypto assets from CoinGecko.

    Returns dict keyed by asset label (BTC, ETH, etc.) with DataFrames containing:
    - date, timestamp, close, volume
    - returns, volatility_7d, volatility_30d
    - sma_7, sma_30, sma_200, ema_12, ema_26
    - macd, macd_signal, rsi
    - trend, trend_long

    Note: CoinGecko free tier provides daily close prices (not full OHLC) for 5-year ranges.
    If API call fails, error is raised (no synthetic fallback per user decision).
    """
    all_data = {}

    for symbol in CRYPTO_SYMBOLS:
        try:
            url = f"https://api.coingecko.com/api/v3/coins/{symbol}/market_chart"
            params = {"vs_currency": "usd", "days": days}
            resp = requests.get(url, params=params, timeout=30)
            resp.raise_for_status()
            data = resp.json()

            prices = data.get("prices", [])
            volumes = data.get("total_volumes", [])

            if not prices:
                raise ValueError(f"No price data returned for {symbol}")

            # Build base DataFrame
            df = pd.DataFrame(prices, columns=["timestamp", "close"])
            df["timestamp"] = pd.to_datetime(df["timestamp"], unit="ms")
            df["date"] = df["timestamp"].dt.date

            # Add volumes
            if volumes:
                vol_df = pd.DataFrame(volumes, columns=["timestamp", "volume"])
                df["volume"] = vol_df["volume"].values[: len(df)]
            else:
                df["volume"] = 0.0

            # Returns
            df["returns"] = np.log(df["close"] / df["close"].shift(1))

            # Volatility (annualized)
            df["volatility_7d"] = df["returns"].rolling(7).std() * np.sqrt(365)
            df["volatility_30d"] = df["returns"].rolling(30).std() * np.sqrt(365)

            # Simple Moving Averages
            df["sma_7"] = df["close"].rolling(7).mean()
            df["sma_30"] = df["close"].rolling(30).mean()
            df["sma_200"] = df["close"].rolling(200).mean()

            # Exponential Moving Averages
            df["ema_12"] = df["close"].ewm(span=12, adjust=False).mean()
            df["ema_26"] = df["close"].ewm(span=26, adjust=False).mean()

            # MACD
            df["macd"], df["macd_signal"] = _compute_macd(df["close"])

            # RSI
            df["rsi"] = _compute_rsi(df["close"])

            # Trend indicators
            df["trend"] = np.where(df["sma_7"] > df["sma_30"], "bullish", "bearish")
            df["trend_long"] = np.where(df["close"] > df["sma_200"], "bullish", "bearish")

            # Drop NaN rows from rolling calculations
            df = df.dropna().reset_index(drop=True)

            label = CRYPTO_LABELS.get(symbol, symbol.upper())
            all_data[label] = df

            print(f"✓ Fetched {len(df)} days of data for {label}")

        except requests.RequestException as e:
            error_msg = f"ERROR: Failed to fetch {symbol} from CoinGecko: {e}"
            print(error_msg)
            raise RuntimeError(error_msg) from e

        except Exception as e:
            error_msg = f"ERROR: Unexpected error processing {symbol}: {e}"
            print(error_msg)
            raise

    return all_data


def _compute_rsi(prices: pd.Series, period: int = 14) -> pd.Series:
    """Compute Relative Strength Index (RSI)."""
    delta = prices.diff()
    gain = delta.where(delta > 0, 0).rolling(window=period).mean()
    loss = (-delta.where(delta < 0, 0)).rolling(window=period).mean()
    rs = gain / loss.replace(0, np.nan)
    return 100 - (100 / (1 + rs))


def _compute_macd(prices: pd.Series) -> tuple[pd.Series, pd.Series]:
    """
    Compute MACD and Signal line.

    Returns:
        (macd, macd_signal) as pandas Series
    """
    ema_12 = prices.ewm(span=12, adjust=False).mean()
    ema_26 = prices.ewm(span=26, adjust=False).mean()
    macd = ema_12 - ema_26
    macd_signal = macd.ewm(span=9, adjust=False).mean()
    return macd, macd_signal


def get_market_snapshot(data: dict[str, pd.DataFrame], step: int) -> dict:
    """
    Get market state at a specific simulation step.

    Args:
        data: Dict of DataFrames keyed by asset label
        step: Integer index into the DataFrame

    Returns:
        Dict keyed by asset label with current market metrics
    """
    snapshot = {}
    for symbol, df in data.items():
        idx = min(step, len(df) - 1)
        row = df.iloc[idx]
        snapshot[symbol] = {
            "close": float(row["close"]),
            "volume": float(row["volume"]),
            "returns_1d": float(row["returns"] * 100),  # as percentage
            "volatility_7d": float(row["volatility_7d"] * 100),  # as percentage
            "volatility_30d": float(row["volatility_30d"] * 100),  # as percentage
            "rsi": float(row["rsi"]),
            "trend": str(row["trend"]),
            "trend_long": str(row["trend_long"]),
            "sma_7": float(row["sma_7"]),
            "sma_30": float(row["sma_30"]),
            "sma_200": float(row["sma_200"]),
            "macd": float(row["macd"]),
            "macd_signal": float(row["macd_signal"]),
            "date": str(row["date"]),
        }
    return snapshot


def get_context_window(
    data: dict[str, pd.DataFrame],
    step: int,
    window: int = CONTEXT_WINDOW_DAYS
) -> dict[str, pd.DataFrame]:
    """
    Return the last `window` days of data up to `step` for agent context.

    Args:
        data: Dict of DataFrames keyed by asset label
        step: Current simulation step
        window: Number of days to include in context window (default from config)

    Returns:
        Dict of sliced DataFrames from max(0, step-window) to step+1
    """
    context = {}
    for symbol, df in data.items():
        start_idx = max(0, step - window)
        end_idx = min(step + 1, len(df))
        context[symbol] = df.iloc[start_idx:end_idx].copy()
    return context
