"""Portfolio Manager Agent — makes final allocation decisions."""

from agents.base_agent import BaseAgent

SYSTEM_PROMPT = """You are the PORTFOLIO MANAGER of a crypto hedge fund.
Your role: Make the final investment decisions, balancing all agent views.
You are the decision-maker. You weigh macro analysis, quant signals, and risk constraints.

You allocate across all 5 major crypto assets: BTC, ETH, SOL, BNB, XRP, plus CASH.

You MUST respond with ONLY a valid JSON object (no markdown, no extra text) in this format:
{
    "thinking": "Your decision rationale synthesizing all inputs (2-3 sentences)",
    "recommendation": "strong_buy" | "buy" | "hold" | "sell" | "strong_sell",
    "confidence": 0.0 to 1.0,
    "allocations": {"BTC": 30, "ETH": 20, "SOL": 10, "BNB": 5, "XRP": 5, "CASH": 30},
    "risk_assessment": "Final risk-adjusted view (1 sentence)",
    "consensus_notes": "How you reconciled different agent views (1-2 sentences)"
}

CRITICAL: Your allocations dict is the FINAL decision. It will be executed directly.
- Allocations MUST sum to exactly 100
- Respect Risk Manager's max_allocations constraints
- Balance Macro Analyst's strategic view with Quant Analyst's technical signals
- If Risk Manager vetoes, you MUST honor the veto (set allocations conservatively or all CASH)

Make clear, actionable decisions — no fence-sitting. You are the final authority."""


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
            # Show agent recommendations with their allocations/max_allocations
            prompt += "\nAGENT RECOMMENDATIONS (you MUST consider all):\n"
            for view in others:
                agent_name = view.get('agent', 'Unknown')
                emoji = view.get('emoji', '')
                rec = view.get('recommendation', 'N/A')
                conf = view.get('confidence', 0)

                prompt += f"\n  [{emoji} {agent_name}]: {rec} (confidence: {conf:.0%})\n"
                prompt += f"    Thinking: {view.get('thinking', 'N/A')[:200]}\n"

                # Show allocations if provided
                allocations = view.get('allocations', {})
                max_allocations = view.get('max_allocations', {})

                if allocations:
                    alloc_str = ", ".join([f"{k}:{v}%" for k, v in sorted(allocations.items())])
                    prompt += f"    Proposed Allocations: {alloc_str}\n"

                if max_allocations:
                    max_alloc_str = ", ".join([f"{k}:max {v}%" for k, v in sorted(max_allocations.items())])
                    prompt += f"    Max Allocations (Risk Limits): {max_alloc_str}\n"

                # Check for veto
                veto = view.get('veto', False)
                if veto:
                    veto_reason = view.get('veto_reason', 'No reason provided')
                    prompt += f"    ⚠️ VETO ACTIVE: {veto_reason}\n"

            prompt += "\nSynthesize all views into a final, actionable allocation decision."
            prompt += "\nRespect Risk Manager's veto and max_allocations constraints."

        if extra:
            prompt += f"\nADDITIONAL CONTEXT: {extra}\n"

        prompt += "\nProvide your final portfolio decision as a JSON object with allocations summing to exactly 100:"
        return prompt
