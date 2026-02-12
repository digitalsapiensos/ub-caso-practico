"""Multi-agent swarm orchestration — rounds, debate, consensus."""

from agents.macro_analyst import MacroAnalyst
from agents.quant_analyst import QuantAnalyst
from agents.risk_manager import RiskManager
from agents.portfolio_manager import PortfolioManager


class AgentSwarm:
    def __init__(self):
        self.macro = MacroAnalyst()
        self.quant = QuantAnalyst()
        self.risk = RiskManager()
        self.pm = PortfolioManager()
        self.agents = [self.macro, self.quant, self.risk, self.pm]
        self.round_history = []

    def run_round(self, market_snapshot: dict, portfolio_state: dict,
                  extra_context: str = "") -> dict:
        """Run a full agent decision round.

        Flow:
        1. Macro + Quant analyze independently (Phase 1)
        2. Risk Manager reviews their proposals (Phase 2)
        3. Portfolio Manager makes final decision considering all views (Phase 3)

        Returns:
            dict with:
                - phase_1_analysis: [macro_view, quant_view]
                - phase_2_risk: risk_view
                - phase_3_decision: pm_decision
                - allocations: allocation dict {symbol: pct} summing to 100
                - consensus: consensus dict
                - vetoed: bool
                - veto_reason: str
                - events: list of event dicts
        """
        round_data = {
            "phase_1_analysis": [],
            "phase_2_risk": None,
            "phase_3_decision": None,
            "allocations": {},
            "consensus": None,
            "vetoed": False,
            "veto_reason": "",
            "events": [],
        }

        # Phase 1: Independent analysis (Macro + Quant)
        macro_view = self.macro.analyze(market_snapshot, portfolio_state, extra_context=extra_context)
        quant_view = self.quant.analyze(market_snapshot, portfolio_state, extra_context=extra_context)

        round_data["phase_1_analysis"] = [macro_view, quant_view]
        round_data["events"].append({
            "type": "analysis",
            "message": "🌍 Macro Analyst and 📊 Quant Analyst completed independent analysis",
        })

        # Phase 2: Risk Manager reviews
        proposals = [macro_view, quant_view]
        risk_view = self.risk.analyze(
            market_snapshot, portfolio_state,
            other_agents_views=proposals,
            extra_context=extra_context,
        )
        round_data["phase_2_risk"] = risk_view

        veto = risk_view.get("veto", False)
        round_data["vetoed"] = veto
        round_data["veto_reason"] = risk_view.get("veto_reason", "")

        if veto:
            round_data["events"].append({
                "type": "veto",
                "message": f"🛡️ Risk Manager VETOED: {risk_view.get('veto_reason', 'Too risky')}",
            })
        else:
            round_data["events"].append({
                "type": "approved",
                "message": "🛡️ Risk Manager approved — risk within acceptable limits",
            })

        # Phase 3: Portfolio Manager final decision
        all_views = [macro_view, quant_view, risk_view]
        pm_decision = self.pm.analyze(
            market_snapshot, portfolio_state,
            other_agents_views=all_views,
            extra_context=extra_context,
        )
        round_data["phase_3_decision"] = pm_decision

        # Extract allocations from PM decision (replaces _generate_trades)
        allocations = self._extract_allocations(pm_decision, risk_view)
        round_data["allocations"] = allocations

        # Determine consensus
        recommendations = [
            macro_view.get("recommendation", "hold"),
            quant_view.get("recommendation", "hold"),
            risk_view.get("recommendation", "hold"),
            pm_decision.get("recommendation", "hold"),
        ]
        round_data["consensus"] = self._calculate_consensus(recommendations)

        round_data["events"].append({
            "type": "decision",
            "message": f"👔 Portfolio Manager decision: {pm_decision.get('recommendation', 'hold').upper()} "
                       f"(consensus: {round_data['consensus']['level']})",
        })

        self.round_history.append(round_data)
        return round_data

    def _extract_allocations(self, pm_decision: dict, risk_view: dict) -> dict:
        """Extract allocation percentages from PM decision, applying risk caps and veto.

        Args:
            pm_decision: Portfolio Manager's decision dict
            risk_view: Risk Manager's assessment dict

        Returns:
            dict mapping symbols to allocation percentages (summing to 100)
        """
        # If vetoed, return all-cash allocation
        if risk_view.get("veto", False):
            return {"CASH": 100}

        # Extract allocations from PM decision
        allocations = pm_decision.get("allocations", {})

        # Fallback: if PM didn't provide allocations, construct from targets
        if not allocations:
            targets = pm_decision.get("targets", {})
            if targets:
                # Treat targets as allocation percentages
                allocations = targets.copy()
                # Ensure CASH is present
                total = sum(allocations.values())
                if total < 100:
                    allocations["CASH"] = 100 - total
                elif total > 100:
                    # Normalize to 100
                    scale = 100 / total
                    allocations = {k: v * scale for k, v in allocations.items()}
            else:
                # No allocations or targets, default to all cash
                return {"CASH": 100}

        # Apply risk manager's max_allocations as caps
        max_allocations = risk_view.get("max_allocations", {})
        if max_allocations:
            capped = {}
            for symbol, pm_alloc in allocations.items():
                if symbol in max_allocations:
                    # Cap at risk manager's limit
                    capped[symbol] = min(pm_alloc, max_allocations[symbol])
                else:
                    # No cap specified, use PM allocation
                    capped[symbol] = pm_alloc
            allocations = capped

        # Normalize to ensure sum is exactly 100
        total = sum(allocations.values())
        if total > 0:
            # Scale to 100
            allocations = {k: (v / total) * 100 for k, v in allocations.items()}
        else:
            # All allocations were zero, default to CASH
            return {"CASH": 100}

        # Add CASH to ensure we have 100%
        if "CASH" not in allocations:
            allocations["CASH"] = 100 - sum(allocations.values())

        # Final normalization pass (handle floating point errors)
        total = sum(allocations.values())
        if abs(total - 100) > 0.01:
            # Adjust CASH to make it exactly 100
            if "CASH" in allocations:
                allocations["CASH"] += (100 - total)
            else:
                allocations["CASH"] = 100 - sum(v for k, v in allocations.items() if k != "CASH")

        return allocations

    def _calculate_consensus(self, recommendations: list[str]) -> dict:
        """Calculate consensus level from agent recommendations."""
        buy_signals = sum(1 for r in recommendations if r in ("buy", "strong_buy"))
        sell_signals = sum(1 for r in recommendations if r in ("sell", "strong_sell"))
        hold_signals = sum(1 for r in recommendations if r == "hold")

        total = len(recommendations)
        if buy_signals >= 3:
            return {"level": "Strong Consensus BUY", "strength": buy_signals / total, "direction": "buy"}
        if sell_signals >= 3:
            return {"level": "Strong Consensus SELL", "strength": sell_signals / total, "direction": "sell"}
        if buy_signals >= 2:
            return {"level": "Majority BUY", "strength": buy_signals / total, "direction": "buy"}
        if sell_signals >= 2:
            return {"level": "Majority SELL", "strength": sell_signals / total, "direction": "sell"}
        if hold_signals >= 2:
            return {"level": "Consensus HOLD", "strength": hold_signals / total, "direction": "hold"}
        return {"level": "Split — No Consensus", "strength": 0.25, "direction": "mixed"}

    def get_agent_states(self) -> list[dict]:
        """Get current state of all agents for dashboard display."""
        states = []
        for agent in self.agents:
            last = agent.last_analysis or {}
            state = {
                "name": agent.name,
                "emoji": agent.emoji,
                "role": agent.role,
                "recommendation": last.get("recommendation", "waiting"),
                "confidence": last.get("confidence", 0),
                "thinking": last.get("thinking", "Awaiting market data..."),
                "risk_assessment": last.get("risk_assessment", ""),
            }
            # Add allocations if available
            if "allocations" in last:
                state["allocations"] = last["allocations"]
            if "max_allocations" in last:
                state["max_allocations"] = last["max_allocations"]
            states.append(state)
        return states

    def reset(self):
        """Reset all agents and round history."""
        for agent in self.agents:
            agent.last_analysis = None
            agent.history = []
        self.round_history = []
