import os
from dotenv import load_dotenv

load_dotenv()

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "")

# Market config
CRYPTO_SYMBOLS = ["bitcoin", "ethereum", "solana"]
CRYPTO_LABELS = {"bitcoin": "BTC", "ethereum": "ETH", "solana": "SOL"}
HISTORY_DAYS = 90

# Portfolio config
INITIAL_CAPITAL = 1_000_000  # $1M starting capital
MAX_POSITION_PCT = 0.40  # Max 40% in single asset
RISK_FREE_RATE = 0.05  # 5% annual

# Agent config
AGENT_TEMPERATURE = 0.7
AGENT_MODEL = "gemini-2.0-flash"

# Simulation
DEFAULT_SPEED = 1  # seconds between rounds
