import os
from dotenv import load_dotenv

load_dotenv()

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "")

# Market config
CRYPTO_SYMBOLS = ["bitcoin", "ethereum", "solana", "binancecoin", "ripple"]
CRYPTO_LABELS = {
    "bitcoin": "BTC",
    "ethereum": "ETH",
    "solana": "SOL",
    "binancecoin": "BNB",
    "ripple": "XRP"
}
HISTORY_DAYS = 1825  # 5 years of historical data

# Benchmark
BENCHMARK_ASSET = "BTC"  # Buy-and-hold benchmark for comparison

# Portfolio config
INITIAL_CAPITAL = 1_000_000  # $1M starting capital
MAX_POSITION_PCT = 0.40  # Max 40% in single asset
RISK_FREE_RATE = 0.05  # 5% annual

# Agent config
AGENT_TEMPERATURE = 0.7
AGENT_MODEL = "gemini-2.0-flash"

# Simulation / Backtesting config
DEFAULT_STEP_SIZE = "daily"  # daily, weekly — configurable from dashboard
STEP_SIZE_OPTIONS = ["daily", "weekly"]

# Rolling window size for agent context (balance between signal and token cost)
CONTEXT_WINDOW_DAYS = 90  # Last 90 days of data provided to agents per decision
