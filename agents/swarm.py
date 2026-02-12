"""Multi-agent swarm orchestration — rounds, debate, consensus."""

from agents.macro_analyst import MacroAnalyst
from agents.quant_analyst import QuantAnalyst
from agents.risk_manager import RiskManager
from agents.portfolio_manager import PortfolioManager
from portfolio.portfolio import Trade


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
        1. Macro + Quant analyze independently (Round 1)
        2. Risk Manager reviews their proposals (Round 2)
        3. Portfolio Manager makes final decision considering all views (Round 3)
        """
        round_data = {
            "phase_1_analysis": [],
            "phase_2_risk": None,
            "phase_3_decision": None,
            "trades": [],
            "consensus": None,
            "events": [],
        }

        # Phase 1: Independent analysis (Macro + Quant)
        macro_view = self.macro.analyze(market_snapshot, portfolio_state, extra_context=extra_context)
        quant_view = self.quant.analyze(market_snapshot, portfolio_state, extra_context=extra_context)

        round_data["phase_1_analysis"] = [macro_view, quant_view]
        round_data["events"].append({
            "type": "analysis",
            "message": f"🌍 Macro Analyst and 📊 Quant Analyst completed independent analysis",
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

        # Generate trades from PM decision
        trades = self._generate_trades(pm_decision, risk_view, market_snapshot)
        round_data["trades"] = trades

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

    def _generate_trades(self, pm_decision: dict, risk_view: dict,
                         market_snapshot: dict) -> list[Trade]:
        """Convert PM decision into executable trades."""
        trades_data = pm_decision.get("trades", [])
        veto = risk_view.get("veto", False)
        trades = []

        for t in trades_data:
            symbol = t.get("symbol", "BTC")
            action = t.get("action", "hold")
            if action == "hold":
                continue

            alloc_pct = t.get("allocation_pct", 5)
            price = market_snapshot.get(symbol, {}).get("price", 0)

            if price <= 0:
                continue

            amount_usd = alloc_pct * 10000  # rough scaling
            quantity = amount_usd / price

            trade = Trade(
                step=0,  # filled by caller
                action=action,
                symbol=symbol,
                amount_usd=amount_usd,
                price=price,
                quantity=quantity,
                agent="Portfolio Manager",
                reasoning=t.get("reason", ""),
                vetoed=veto,
                veto_reason=risk_view.get("veto_reason", "") if veto else "",
            )
            trades.append(trade)

        # If no explicit trades but recommendation is clear, create one
        if not trades and not veto:
            rec = pm_decision.get("recommendation", "hold")
            targets = pm_decision.get("targets", {})
            if rec in ("buy", "strong_buy") and targets:
                for symbol, pct in targets.items():
                    if symbol in market_snapshot and pct > 0:
                        price = market_snapshot[symbol]["price"]
                        amount = pct * 10000
                        trades.append(Trade(
                            step=0,
                            action="buy",
                            symbol=symbol,
                            amount_usd=amount,
                            price=price,
                            quantity=amount / price,
                            agent="Portfolio Manager",
                            reasoning=f"Target allocation: {pct}%",
                        ))
            elif rec in ("sell", "strong_sell") and targets:
                for symbol, pct in targets.items():
                    if symbol in market_snapshot and pct < 10:
                        price = market_snapshot[symbol]["price"]
                        trades.append(Trade(
                            step=0,
                            action="sell",
                            symbol=symbol,
                            amount_usd=0,
                            price=price,
                            quantity=1e18,  # sell all — portfolio caps it
                            agent="Portfolio Manager",
                            reasoning=f"Reducing position in {symbol}",
                        ))

        return trades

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
            states.append({
                "name": agent.name,
                "emoji": agent.emoji,
                "role": agent.role,
                "recommendation": last.get("recommendation", "waiting"),
                "confidence": last.get("confidence", 0),
                "thinking": last.get("thinking", "Awaiting market data..."),
                "risk_assessment": last.get("risk_assessment", ""),
            })
        return states

    def reset(self):
        for agent in self.agents:
            agent.last_analysis = None
            agent.history = []
        self.round_history = []
