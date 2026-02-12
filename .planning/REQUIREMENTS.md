# Requirements: AutoHedge DAO

**Defined:** 2026-02-12
**Core Value:** Visually observe and interact with a multi-agent AI swarm making crypto investment decisions in real-time

## v1 Requirements

### Market Simulation

- [ ] **MKT-01**: System fetches real historical crypto price data (BTC, ETH, SOL) via free API
- [ ] **MKT-02**: Market simulator replays historical data with configurable speed
- [ ] **MKT-03**: User can inject market events (crash, rally, regulation news) that affect simulation
- [ ] **MKT-04**: Market state includes price, volume, volatility, and trend indicators

### AI Agents

- [ ] **AGT-01**: Macro Analyst agent analyzes market trends and macro conditions via Gemini LLM
- [ ] **AGT-02**: Quant Analyst agent runs quantitative analysis on price data via Gemini LLM
- [ ] **AGT-03**: Risk Manager agent evaluates portfolio risk and can veto trades via Gemini LLM
- [ ] **AGT-04**: Portfolio Manager agent makes final allocation decisions via Gemini LLM
- [ ] **AGT-05**: Each agent produces visible structured reasoning (thinking, analysis, recommendation)
- [ ] **AGT-06**: Agents interact in rounds — each sees others' recommendations before final decision

### Portfolio & Risk

- [ ] **PRT-01**: Portfolio tracks positions, cash, and total value over time
- [ ] **PRT-02**: System calculates real-time PnL, Sharpe ratio, max drawdown
- [ ] **PRT-03**: Risk Manager can veto operations that exceed risk thresholds
- [ ] **PRT-04**: Portfolio history is visualized as performance chart

### DAO Governance

- [ ] **DAO-01**: Simulated DAO token holders can vote on strategy proposals
- [ ] **DAO-02**: If portfolio performance drops below threshold, DAO intervention triggers
- [ ] **DAO-03**: DAO votes are visualized in the dashboard

### Dashboard

- [ ] **DSH-01**: Streamlit dashboard with visually compelling dark theme
- [ ] **DSH-02**: Live agent activity feed showing reasoning, debates, and decisions
- [ ] **DSH-03**: Real-time portfolio performance charts (PnL, allocation, metrics)
- [ ] **DSH-04**: Market data visualization (price charts, indicators)
- [ ] **DSH-05**: Interactive controls panel (speed, inject events, adjust risk parameters)
- [ ] **DSH-06**: Agent "hive" visualization showing agent states and interactions

## v2 Requirements

### Enhanced Features

- **ENH-01**: Live API connection to real-time crypto prices
- **ENH-02**: Multiple portfolio strategies running in parallel for comparison
- **ENH-03**: Detailed agent memory and learning across simulation rounds
- **ENH-04**: Export simulation results to PDF/CSV

## Out of Scope

| Feature | Reason |
|---------|--------|
| Real trading execution | Simulation only — no real money at stake |
| Blockchain smart contracts | Mock governance sufficient for demo |
| User authentication | Open access for class session |
| Mobile responsive design | Desktop Streamlit dashboard sufficient |
| Persistent database | In-memory simulation for speed |

## Traceability

| Requirement | Phase | Status |
|-------------|-------|--------|
| MKT-01 | Phase 1 | Pending |
| MKT-02 | Phase 1 | Pending |
| MKT-03 | Phase 3 | Pending |
| MKT-04 | Phase 1 | Pending |
| AGT-01 | Phase 2 | Pending |
| AGT-02 | Phase 2 | Pending |
| AGT-03 | Phase 2 | Pending |
| AGT-04 | Phase 2 | Pending |
| AGT-05 | Phase 2 | Pending |
| AGT-06 | Phase 2 | Pending |
| PRT-01 | Phase 1 | Pending |
| PRT-02 | Phase 1 | Pending |
| PRT-03 | Phase 2 | Pending |
| PRT-04 | Phase 3 | Pending |
| DAO-01 | Phase 3 | Pending |
| DAO-02 | Phase 3 | Pending |
| DAO-03 | Phase 3 | Pending |
| DSH-01 | Phase 3 | Pending |
| DSH-02 | Phase 3 | Pending |
| DSH-03 | Phase 3 | Pending |
| DSH-04 | Phase 3 | Pending |
| DSH-05 | Phase 3 | Pending |
| DSH-06 | Phase 3 | Pending |

**Coverage:**
- v1 requirements: 23 total
- Mapped to phases: 23
- Unmapped: 0

---
*Requirements defined: 2026-02-12*
*Last updated: 2026-02-12 after initial definition*
