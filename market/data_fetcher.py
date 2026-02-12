"""Fetch historical crypto price data from CoinGecko API with synthetic fallback."""

import requests
import pandas as pd
import numpy as np

from config import CRYPTO_SYMBOLS, CRYPTO_LABELS, HISTORY_DAYS, CONTEXT_WINDOW_DAYS


# Realistic base prices and volatility profiles for synthetic data generation
_SYNTHETIC_PROFILES = {
    "bitcoin": {"base_price": 30000, "annual_drift": 0.15, "annual_vol": 0.65, "base_volume": 25e9},
    "ethereum": {"base_price": 2000, "annual_drift": 0.20, "annual_vol": 0.75, "base_volume": 12e9},
    "solana": {"base_price": 25, "annual_drift": 0.30, "annual_vol": 0.95, "base_volume": 1.5e9},
    "binancecoin": {"base_price": 300, "annual_drift": 0.10, "annual_vol": 0.60, "base_volume": 1.2e9},
    "ripple": {"base_price": 0.50, "annual_drift": 0.05, "annual_vol": 0.80, "base_volume": 1.0e9},
}


def _generate_synthetic_data(symbol: str, days: int) -> pd.DataFrame:
    """Generate realistic synthetic price data using geometric Brownian motion."""
    profile = _SYNTHETIC_PROFILES.get(symbol, _SYNTHETIC_PROFILES["bitcoin"])
    np.random.seed(hash(symbol) % 2**31)

    dt = 1 / 365
    n = days
    drift = profile["annual_drift"]
    vol = profile["annual_vol"]
    price = profile["base_price"]

    timestamps = pd.date_range(end=pd.Timestamp.now(), periods=n, freq="D")
    prices = [price]
    for _ in range(n - 1):
        shock = np.random.normal(0, 1)
        price *= np.exp((drift - 0.5 * vol**2) * dt + vol * np.sqrt(dt) * shock)
        prices.append(price)

    volumes = np.random.lognormal(
        mean=np.log(profile["base_volume"]), sigma=0.3, size=n
    )

    df = pd.DataFrame({
        "timestamp": timestamps,
        "close": prices,
        "volume": volumes,
    })
    df["date"] = df["timestamp"].dt.date
    return df


def fetch_historical_prices(days: int = HISTORY_DAYS) -> dict[str, pd.DataFrame]:
    """
    Fetch historical daily OHLCV data for configured crypto assets from CoinGecko.
    Falls back to realistic synthetic data if API is unavailable (401, rate-limited, etc.).

    Returns dict keyed by asset label (BTC, ETH, etc.) with DataFrames containing:
    - date, timestamp, close, volume
    - returns, volatility_7d, volatility_30d
    - sma_7, sma_30, sma_200, ema_12, ema_26
    - macd, macd_signal, rsi
    - trend, trend_long
    """
    all_data = {}
    use_synthetic = False

    for symbol in CRYPTO_SYMBOLS:
        label = CRYPTO_LABELS.get(symbol, symbol.upper())

        if not use_synthetic:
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

                df = pd.DataFrame(prices, columns=["timestamp", "close"])
                df["timestamp"] = pd.to_datetime(df["timestamp"], unit="ms")
                df["date"] = df["timestamp"].dt.date

                if volumes:
                    vol_df = pd.DataFrame(volumes, columns=["timestamp", "volume"])
                    df["volume"] = vol_df["volume"].values[: len(df)]
                else:
                    df["volume"] = 0.0

                print(f"✓ Fetched {len(df)} days of data for {label} (CoinGecko)")

            except (requests.RequestException, ValueError) as e:
                print(f"⚠ CoinGecko unavailable for {symbol}: {e}")
                print("↳ Switching to synthetic data for all assets (demo mode)")
                use_synthetic = True
                df = _generate_synthetic_data(symbol, days)
                print(f"✓ Generated {len(df)} days of synthetic data for {label}")
        else:
            df = _generate_synthetic_data(symbol, days)
            print(f"✓ Generated {len(df)} days of synthetic data for {label}")

        # Technical indicators (same for real or synthetic data)
        df["returns"] = np.log(df["close"] / df["close"].shift(1))
        df["volatility_7d"] = df["returns"].rolling(7).std() * np.sqrt(365)
        df["volatility_30d"] = df["returns"].rolling(30).std() * np.sqrt(365)
        df["sma_7"] = df["close"].rolling(7).mean()
        df["sma_30"] = df["close"].rolling(30).mean()
        df["sma_200"] = df["close"].rolling(200).mean()
        df["ema_12"] = df["close"].ewm(span=12, adjust=False).mean()
        df["ema_26"] = df["close"].ewm(span=26, adjust=False).mean()
        df["macd"], df["macd_signal"] = _compute_macd(df["close"])
        df["rsi"] = _compute_rsi(df["close"])
        df["trend"] = np.where(df["sma_7"] > df["sma_30"], "bullish", "bearish")
        df["trend_long"] = np.where(df["close"] > df["sma_200"], "bullish", "bearish")

        df = df.dropna().reset_index(drop=True)
        all_data[label] = df

    if use_synthetic:
        print("\n📊 Running in DEMO MODE with synthetic data (CoinGecko API unavailable)")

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
