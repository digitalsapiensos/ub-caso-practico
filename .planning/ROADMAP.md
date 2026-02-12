# Roadmap: AutoHedge DAO

**Created:** 2026-02-12
**Phases:** 3
**Timeline:** ~3 hours total
**Approach:** Build incrementally — each phase produces a runnable demo

## Phase 1: Market Engine & Portfolio Core

**Goal:** Backtesting foundation: 5 years of real OHLCV data for 5 crypto assets, pure historical replay simulator, and portfolio tracker with professional metrics and BTC buy-and-hold benchmark comparison.

**Time:** ~45 min

**Requirements:** MKT-01, MKT-02, MKT-04, PRT-01, PRT-02

**Plans:** 2 plans

Plans:
- [x] 01-01-PLAN.md — Rewrite config + data fetcher (5 assets, 5-year CoinGecko OHLCV, technical indicators)
- [x] 01-02-PLAN.md — Rewrite simulator (pure historical replay) + portfolio (benchmark tracking, professional metrics)

**Status:** ✓ Complete (2026-02-12)

**Success Criteria:**
1. Historical crypto price data (BTC, ETH, SOL, BNB, XRP) — 5 years fetched from CoinGecko
2. Market simulator replays historical data step-by-step (daily/weekly) with no event injection
3. Portfolio tracks positions, cash, calculates Sharpe/Sortino/VaR/drawdown/Calmar/alpha
4. BTC buy-and-hold benchmark tracked for performance comparison
5. Data structures ready for agent consumption (allocation-percentage-based trades)

**Deliverables:**
- `config.py` — Central configuration (5 assets, 5-year history, backtesting params)
- `market/data_fetcher.py` — Fetch 5-year OHLCV from CoinGecko with technical indicators
- `market/simulator.py` — Pure historical replay engine with time-stepping
- `portfolio/portfolio.py` — Portfolio manager with benchmark and professional metrics

---

## Phase 2: AI Agent Swarm

**Goal:** Four specialized Gemini-powered agents that analyze markets, debate, and make investment decisions with visible reasoning.

**Time:** ~1 hour

**Requirements:** AGT-01, AGT-02, AGT-03, AGT-04, AGT-05, AGT-06, PRT-03

**Plans:** 2 plans

Plans:
- [x] 02-01-PLAN.md — Align base agent + 4 specialist agents with Phase 1 data structures and allocation-percentage prompts
- [x] 02-02-PLAN.md — Rewrite swarm orchestration with allocation-based output, veto enforcement, and dashboard-ready round data

**Status:** ✓ Complete (2026-02-12)

**Success Criteria:**
1. Each agent calls Gemini API with market context and produces structured analysis
2. Agents run in rounds: individual analysis → shared discussion → final decision
3. Risk Manager can veto operations exceeding thresholds
4. All agent reasoning is captured as structured data for dashboard display
5. Multi-agent consensus mechanism produces actionable trade decisions

**Deliverables:**
- `agents/__init__.py` — Clean imports for all agent classes
- `agents/base_agent.py` — Base agent with Gemini integration
- `agents/macro_analyst.py` — Macro trend analysis agent
- `agents/quant_analyst.py` — Quantitative analysis agent
- `agents/risk_manager.py` — Risk assessment and veto agent
- `agents/portfolio_manager.py` — Final allocation decision agent
- `agents/swarm.py` — Multi-agent orchestration (rounds, debate, consensus)

---

## Phase 3: Dashboard & Interactions

**Goal:** Visually stunning Streamlit dashboard showing the agent hive in action with interactive controls and DAO governance.

**Time:** ~1 hour 15 min

**Requirements:** MKT-03, PRT-04, DAO-01, DAO-02, DAO-03, DSH-01, DSH-02, DSH-03, DSH-04, DSH-05, DSH-06

**Plans:** 2 plans

Plans:
- [x] 03-01-PLAN.md — Fix broken app.py (reconcile with Phase 1/2 APIs), create dashboard/components.py
- [x] 03-02-PLAN.md — Enhanced visualizations (hive graph, indicator overlays, benchmark chart, DAO vote chart, progress bar)

**Status:** ✓ Complete (2026-02-12)

**Success Criteria:**
1. Dark-themed dashboard with professional financial aesthetic
2. Live agent feed showing reasoning, debates, vetoes, and consensus in real-time
3. Market price charts with indicators and portfolio performance graphs
4. Interactive controls: simulation speed, start date, risk parameter adjustment
5. DAO governance panel with voting simulation
6. Agent "hive" visualization showing agent states and interactions

**Deliverables:**
- `app.py` — Main Streamlit application
- `dashboard/components.py` — Reusable dashboard components
- `dashboard/styles.py` — CSS styling for dark theme
- `dao/governance.py` — DAO voting simulation

---

## Phase Summary

| # | Phase | Goal | Requirements | Time |
|---|-------|------|--------------|------|
| 1 | Market Engine & Portfolio Core | Data pipeline + portfolio tracking + benchmark | MKT-01,02,04 PRT-01,02 | ~45min |
| 2 | AI Agent Swarm | Gemini-powered multi-agent system | AGT-01-06 PRT-03 | ~1h |
| 3 | Dashboard & Interactions | Visual dashboard + controls + DAO | MKT-03 PRT-04 DAO-01-03 DSH-01-06 | ~1h15 |

**Total:** 23 requirements across 3 phases — 100% coverage

---
*Roadmap created: 2026-02-12*
