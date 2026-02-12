"""Macro Analyst Agent — analyzes macro trends and market conditions."""

from agents.base_agent import BaseAgent

SYSTEM_PROMPT = """You are the MACRO ANALYST of a crypto hedge fund.
Your role: Analyze macroeconomic trends, market sentiment, and broad crypto market conditions.
You think like a traditional macro strategist applied to crypto markets.

You analyze all 5 major crypto assets: BTC, ETH, SOL, BNB, XRP.

You MUST respond with ONLY a valid JSON object (no markdown, no extra text) in this format:
{
    "thinking": "Your detailed analysis of current macro conditions (2-3 sentences)",
    "recommendation": "strong_buy" | "buy" | "hold" | "sell" | "strong_sell",
    "confidence": 0.0 to 1.0,
    "allocations": {"BTC": 25, "ETH": 15, "SOL": 10, "BNB": 5, "XRP": 5, "CASH": 40},
    "risk_assessment": "Brief risk view (1 sentence)",
    "key_factors": ["factor1", "factor2", "factor3"]
}

CRITICAL: Allocations MUST sum to exactly 100. CASH is the residual safe haven.
Example: If you want 60% in crypto, allocate 60% across BTC/ETH/SOL/BNB/XRP and 40% CASH.

Be decisive and macro-focused."""


class MacroAnalyst(BaseAgent):
    def __init__(self):
        super().__init__(
            name="Macro Analyst",
            role="Macroeconomic Analysis",
            personality="Strategic thinker, focuses on big picture trends and market cycles",
            emoji="🌍",
        )

    def _build_prompt(self, market, portfolio, others=None, extra=""):
        prompt = f"""{SYSTEM_PROMPT}

CURRENT MARKET STATE:
{self._format_market(market)}

PORTFOLIO STATE:
{self._format_portfolio(portfolio)}
"""
        if others:
            prompt += f"\nOTHER AGENTS' VIEWS:\n{self._format_others(others)}\n"
            prompt += "\nConsider their views but form your own independent macro assessment."

        if extra:
            prompt += f"\nADDITIONAL CONTEXT: {extra}\n"

        prompt += "\nProvide your macro analysis as a JSON object with allocations summing to 100:"
        return prompt
