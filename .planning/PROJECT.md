# AutoHedge DAO

## What This Is

A visually rich, interactive simulation of a crypto hedge fund managed by a swarm of specialized AI agents (powered by Google Gemini) with DAO governance. Built as a Streamlit dashboard where participants from a Fintech Master's program can watch agents debate, analyze real crypto markets, and make investment decisions in real-time — like observing a living "hive" of financial intelligence.

## Core Value

Participants can visually observe and interact with a multi-agent AI system making real-time investment decisions on crypto markets, seeing each agent's reasoning, debates, consensus, and the resulting portfolio performance.

## Requirements

### Validated

(None yet — ship to validate)

### Active

- [ ] Real-time crypto market data integration (historical replay + live prices)
- [ ] Multi-agent system with specialized roles (Macro Analyst, Quant, Risk Manager, Portfolio Manager)
- [ ] Agents powered by real Gemini LLM API calls with visible reasoning
- [ ] Agent interaction visualization — see debates, vetoes, consensus
- [ ] Dynamic risk control (PnL, Sharpe ratio, drawdown tracking)
- [ ] DAO governance simulation (voting on strategy changes)
- [ ] Visually stunning Streamlit dashboard showing the agent "hive"
- [ ] Interactive controls for users (inject events, adjust parameters, trigger scenarios)
- [ ] Portfolio performance tracking with financial metrics

### Out of Scope

- Real trading execution — simulation only, no real money
- Smart contract deployment to blockchain — mock/simulated governance
- Mobile app — web dashboard only
- User authentication — open access for the class session

## Context

- **Audience**: Fintech Master's program participants (30+ people)
- **Session**: ~3 hour live build and demo session
- **Technical**: Python + Streamlit, Gemini API for agents, crypto price APIs
- **Goal**: Tangible, functional tool everyone can interact with during the session
- **Visual priority**: The dashboard must be visually impressive — showing agent thinking, interactions, and portfolio state in a compelling way

## Constraints

- **Timeline**: 3 hours to build something functional and visually compelling
- **AI Backend**: Google Gemini API (keys provided by participants)
- **Stack**: Python + Streamlit (as specified in original idea)
- **Data**: Real crypto market data via free APIs (CoinGecko, etc.)
- **Deployment**: Local execution, participants access via shared screen or local install

## Key Decisions

| Decision | Rationale | Outcome |
|----------|-----------|---------|
| Gemini for agents | Participant-provided API keys, good for structured reasoning | — Pending |
| Streamlit for dashboard | Quick to build, specified in requirements, rich visualization | — Pending |
| Historical + synthetic data | Historical replay for realism, synthetic events for drama | — Pending |
| Rule-based + LLM hybrid | LLM for reasoning/narrative, rules for risk limits/execution | — Pending |

---
*Last updated: 2026-02-12 after initialization*
