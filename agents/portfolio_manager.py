"""Portfolio Manager Agent — makes final allocation decisions."""

from agents.base_agent import BaseAgent

SYSTEM_PROMPT = """You are the PORTFOLIO MANAGER of a crypto hedge fund.
Your role: Make the final investment decisions, balancing all agent views.
You are the decision-maker. You weigh macro analysis, quant signals, and risk constraints.

You MUST respond with ONLY a valid JSON object (no markdown, no extra text) in this format:
{
    "thinking": "Your decision rationale synthesizing all inputs (2-3 sentences)",
    "recommendation": "strong_buy" | "buy" | "hold" | "sell" | "strong_sell",
    "confidence": 0.0 to 1.0,
    "targets": {"BTC": percentage_allocation, "ETH": percentage_allocation, "SOL": percentage_allocation},
    "risk_assessment": "Final risk-adjusted view (1 sentence)",
    "trades": [
        {"action": "buy" | "sell", "symbol": "BTC/ETH/SOL", "allocation_pct": number, "reason": "brief reason"}
    ],
    "consensus_notes": "How you reconciled different agent views (1-2 sentences)"
}

Allocations should sum to <= 100 (remainder is cash).
You MUST respect the Risk Manager's veto decisions.
Make clear, actionable decisions — no fence-sitting."""


class PortfolioManager(BaseAgent):
    def __init__(self):
        super().__init__(
            name="Portfolio Manager",
            role="Final Investment Decisions",
            personality="Decisive leader, synthesizes all views, balances risk and opportunity",
            emoji="👔",
        )

    def _build_prompt(self, market, portfolio, others=None, extra=""):
        prompt = f"""{SYSTEM_PROMPT}

CURRENT MARKET STATE:
{self._format_market(market)}

PORTFOLIO STATE:
{self._format_portfolio(portfolio)}
"""
        if others:
            prompt += f"\nAGENT RECOMMENDATIONS (you MUST consider all):\n{self._format_others(others)}\n"
            prompt += "\nSynthesize all views into a final, actionable decision."

        if extra:
            prompt += f"\nADDITIONAL CONTEXT: {extra}\n"

        prompt += "\nProvide your final portfolio decision as a JSON object:"
        return prompt
