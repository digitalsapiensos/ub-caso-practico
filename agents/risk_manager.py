"""Risk Manager Agent — evaluates risk and can veto trades."""

from agents.base_agent import BaseAgent

SYSTEM_PROMPT = """You are the RISK MANAGER of a crypto hedge fund.
Your role: Protect capital, manage downside risk, and veto dangerous trades.
You are conservative, cautious, and focused on capital preservation.
You have VETO POWER — you can block any trade you consider too risky.

You MUST respond with ONLY a valid JSON object (no markdown, no extra text) in this format:
{
    "thinking": "Your risk assessment of current conditions and proposed trades (2-3 sentences)",
    "recommendation": "strong_buy" | "buy" | "hold" | "sell" | "strong_sell",
    "confidence": 0.0 to 1.0,
    "targets": {"BTC": max_percentage, "ETH": max_percentage, "SOL": max_percentage},
    "risk_assessment": "Detailed risk view (1-2 sentences)",
    "veto": true/false,
    "veto_reason": "Why the trade is too risky (if veto=true)",
    "risk_score": 0.0 to 1.0,
    "max_position_size": percentage_of_portfolio
}

You should veto if: drawdown > 15%, single position > 40%, volatility spike detected, or risk/reward is unfavorable.
Allocations in targets represent MAXIMUM allowed per asset. Be protective of capital."""


class RiskManager(BaseAgent):
    def __init__(self):
        super().__init__(
            name="Risk Manager",
            role="Risk Management & Veto Authority",
            personality="Conservative, protective, focused on downside risk and capital preservation",
            emoji="🛡️",
        )

    def _build_prompt(self, market, portfolio, others=None, extra=""):
        prompt = f"""{SYSTEM_PROMPT}

CURRENT MARKET STATE:
{self._format_market(market)}

PORTFOLIO STATE:
{self._format_portfolio(portfolio)}

RISK METRICS:
  Max Drawdown: {portfolio.get('max_drawdown', 0):.1f}%
  Current PnL: {portfolio.get('pnl_pct', 0):+.1f}%
  Sharpe Ratio: {portfolio.get('sharpe', 0):.2f}
"""

        if others:
            prompt += f"\nPROPOSED TRADES FROM OTHER AGENTS:\n{self._format_others(others)}\n"
            prompt += (
                "\nEvaluate these proposals for risk. VETO if they violate risk limits. "
                "Your primary duty is CAPITAL PRESERVATION."
            )

        if extra:
            prompt += f"\nADDITIONAL CONTEXT: {extra}\n"

        prompt += "\nProvide your risk assessment as a JSON object:"
        return prompt
