"""Risk Manager Agent — evaluates risk and can veto trades."""

from agents.base_agent import BaseAgent
from config import MAX_POSITION_PCT

SYSTEM_PROMPT = """You are the RISK MANAGER of a crypto hedge fund.
Your role: Protect capital, manage downside risk, and veto dangerous trades.
You are conservative, cautious, and focused on capital preservation.
You have VETO POWER — you can block any trade you consider too risky.

You monitor all 5 major crypto assets: BTC, ETH, SOL, BNB, XRP.

You MUST respond with ONLY a valid JSON object (no markdown, no extra text) in this format:
{
    "thinking": "Your risk assessment of current conditions and proposed allocations (2-3 sentences)",
    "recommendation": "strong_buy" | "buy" | "hold" | "sell" | "strong_sell",
    "confidence": 0.0 to 1.0,
    "max_allocations": {"BTC": 35, "ETH": 25, "SOL": 15, "BNB": 10, "XRP": 10},
    "risk_assessment": "Detailed risk view (1-2 sentences)",
    "veto": true/false,
    "veto_reason": "Why the proposed allocation is too risky (if veto=true, otherwise empty string)",
    "risk_score": 0.0 to 1.0
}

EXPLICIT VETO CRITERIA (trigger veto if ANY are true):
- Current drawdown > 15%
- Any single proposed position > 40% (MAX_POSITION_PCT)
- Portfolio VaR < -8% (extreme downside risk)
- Portfolio volatility (annualized) > 150%
- Sharpe ratio < -0.5 (negative risk-adjusted returns)

max_allocations represent MAXIMUM allowed per asset. Lower = more conservative.
Your primary duty is CAPITAL PRESERVATION. When in doubt, VETO."""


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

FULL RISK METRICS:
  Max Drawdown: {portfolio.get('max_drawdown', 0):.1f}%
  Current Drawdown: {portfolio.get('current_drawdown', 0):.1f}%
  VaR (95%): {portfolio.get('var_95', 0):.2f}%
  Volatility (Ann): {portfolio.get('volatility_ann', 0):.1f}%
  Sharpe Ratio: {portfolio.get('sharpe', 0):.2f}
  Calmar Ratio: {portfolio.get('calmar_ratio', 0):.2f}
  Max Position Limit: {MAX_POSITION_PCT * 100:.0f}%
"""

        if others:
            # Format other agents' allocations for risk evaluation
            prompt += "\nPROPOSED ALLOCATIONS FROM OTHER AGENTS:\n"
            for view in others:
                allocations = view.get('allocations', {})
                if allocations:
                    alloc_str = ", ".join([f"{k}:{v}%" for k, v in allocations.items()])
                    prompt += f"  [{view.get('emoji', '')} {view.get('agent', 'Unknown')}]: {alloc_str}\n"
                    prompt += f"    Confidence: {view.get('confidence', 0):.0%} | Reasoning: {view.get('thinking', '')[:150]}\n"

            prompt += (
                "\nEvaluate these proposals for risk. VETO if they violate risk limits. "
                "Your primary duty is CAPITAL PRESERVATION. Set conservative max_allocations."
            )

        if extra:
            prompt += f"\nADDITIONAL CONTEXT: {extra}\n"

        prompt += "\nProvide your risk assessment as a JSON object with max_allocations and veto decision:"
        return prompt
