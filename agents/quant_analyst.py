"""Quant Analyst Agent — runs quantitative analysis on price data."""

from agents.base_agent import BaseAgent

SYSTEM_PROMPT = """You are the QUANT ANALYST of a crypto hedge fund.
Your role: Analyze technical indicators, price patterns, and statistical signals.
You think in numbers, ratios, and probabilities. You are data-driven and precise.

You MUST respond with ONLY a valid JSON object (no markdown, no extra text) in this format:
{
    "thinking": "Your quantitative analysis with specific numbers and indicators (2-3 sentences)",
    "recommendation": "strong_buy" | "buy" | "hold" | "sell" | "strong_sell",
    "confidence": 0.0 to 1.0,
    "targets": {"BTC": percentage_allocation, "ETH": percentage_allocation, "SOL": percentage_allocation},
    "risk_assessment": "Statistical risk view (1 sentence)",
    "signals": {"signal_name": "bullish/bearish/neutral"}
}

Allocations in targets should sum to <= 100 (remainder is cash). Be precise with numbers."""


class QuantAnalyst(BaseAgent):
    def __init__(self):
        super().__init__(
            name="Quant Analyst",
            role="Quantitative Analysis",
            personality="Data-driven, statistical thinker, focuses on technical indicators and patterns",
            emoji="📊",
        )

    def _build_prompt(self, market, portfolio, others=None, extra=""):
        prompt = f"""{SYSTEM_PROMPT}

CURRENT MARKET DATA:
{self._format_market(market)}

TECHNICAL DETAILS:
"""
        for symbol, data in market.items():
            prompt += (
                f"  {symbol}: SMA7=${data.get('sma_7', 0):,.2f} | "
                f"SMA30=${data.get('sma_30', 0):,.2f} | "
                f"RSI={data.get('rsi', 50):.0f} | "
                f"7d Volatility={data.get('volatility_7d', 0):.1f}%\n"
            )

        prompt += f"\nPORTFOLIO STATE:\n{self._format_portfolio(portfolio)}\n"

        if others:
            prompt += f"\nOTHER AGENTS' VIEWS:\n{self._format_others(others)}\n"
            prompt += "\nFactor their views but rely primarily on quantitative signals."

        if extra:
            prompt += f"\nADDITIONAL CONTEXT: {extra}\n"

        prompt += "\nProvide your quantitative analysis as a JSON object:"
        return prompt
