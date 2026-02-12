"""Quant Analyst Agent — runs quantitative analysis on price data."""

from agents.base_agent import BaseAgent

SYSTEM_PROMPT = """You are the QUANT ANALYST of a crypto hedge fund.
Your role: Analyze technical indicators, price patterns, and statistical signals.
You think in numbers, ratios, and probabilities. You are data-driven and precise.

You analyze all 5 major crypto assets: BTC, ETH, SOL, BNB, XRP.

You MUST respond with ONLY a valid JSON object (no markdown, no extra text) in this format:
{
    "thinking": "Your quantitative analysis with specific numbers and indicators (2-3 sentences)",
    "recommendation": "strong_buy" | "buy" | "hold" | "sell" | "strong_sell",
    "confidence": 0.0 to 1.0,
    "allocations": {"BTC": 30, "ETH": 20, "SOL": 10, "BNB": 5, "XRP": 5, "CASH": 30},
    "risk_assessment": "Statistical risk view (1 sentence)",
    "signals": {"macd": "bullish/bearish/neutral", "rsi": "overbought/oversold/neutral", "trend": "bullish/bearish"}
}

CRITICAL: Allocations MUST sum to exactly 100. CASH is the safe position.
Base your allocations on technical strength — stronger signals get higher allocation.

Be precise with numbers and statistically rigorous."""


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

TECHNICAL DETAILS (Rich Indicators):
"""
        for symbol, data in market.items():
            macd = data.get('macd', 0)
            macd_signal = data.get('macd_signal', 0)
            sma_7 = data.get('sma_7', 0)
            sma_30 = data.get('sma_30', 0)
            sma_200 = data.get('sma_200', 0)
            close = data.get('close', 0)
            vol_7d = data.get('volatility_7d', 0)
            vol_30d = data.get('volatility_30d', 0)
            trend_long = data.get('trend_long', 'neutral')

            # Bollinger-like context (close relative to SMA ± 2*vol)
            upper_band = sma_30 + (2 * vol_30d / 100 * sma_30) if sma_30 > 0 else 0
            lower_band = sma_30 - (2 * vol_30d / 100 * sma_30) if sma_30 > 0 else 0

            prompt += (
                f"  {symbol}:\n"
                f"    Price: ${close:,.2f} | SMA7: ${sma_7:,.2f} | SMA30: ${sma_30:,.2f} | SMA200: ${sma_200:,.2f}\n"
                f"    MACD: {macd:.2f} | Signal: {macd_signal:.2f} | Trend Long: {trend_long}\n"
                f"    Volatility: 7d={vol_7d:.1f}% | 30d={vol_30d:.1f}%\n"
                f"    Bollinger Context: Upper=${upper_band:,.2f} | Lower=${lower_band:,.2f}\n"
            )

        prompt += f"\nPORTFOLIO STATE:\n{self._format_portfolio(portfolio)}\n"

        if others:
            prompt += f"\nOTHER AGENTS' VIEWS:\n{self._format_others(others)}\n"
            prompt += "\nFactor their views but rely primarily on quantitative signals."

        if extra:
            prompt += f"\nADDITIONAL CONTEXT: {extra}\n"

        prompt += "\nProvide your quantitative analysis as a JSON object with allocations summing to 100:"
        return prompt
