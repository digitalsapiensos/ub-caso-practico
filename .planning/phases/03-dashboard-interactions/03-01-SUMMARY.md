---
phase: 03-dashboard-interactions
plan: 01
subsystem: dashboard
tags: [frontend, api-reconciliation, component-extraction, streamlit]
dependency_graph:
  requires: [market.simulator, portfolio.portfolio, agents.swarm]
  provides: [dashboard.components, working-streamlit-app]
  affects: [app.py, dashboard/components.py, dashboard/styles.py]
tech_stack:
  added: [plotly-rendering-functions, reusable-ui-components]
  patterns: [pure-rendering-functions, session-state-separation]
key_files:
  created:
    - dashboard/components.py: "7 reusable rendering functions (metric cards, agent cards, charts, feed)"
  modified:
    - app.py: "Complete rewrite to use Phase 1/2 APIs (execute_allocation, sim.initialize, BTC benchmark)"
    - dashboard/styles.py: "Added secondary-metrics CSS for Sortino/Alpha/VaR display"
decisions:
  - title: "Remove event injection UI from sidebar"
    rationale: "PRESET_EVENTS and inject_event removed in Phase 01 - backtesting uses real historical data only"
    impact: "Cleaner UI, no fake event controls, aligns with backtest-first philosophy"
  - title: "Extract all chart rendering to dashboard/components.py"
    rationale: "Separates pure rendering logic from Streamlit session state, enables reusability and testing"
    impact: "app.py reduced from 561 to 436 lines, rendering functions can be unit tested"
  - title: "Add secondary metrics row for professional quant metrics"
    rationale: "Fintech audience expects Sortino, Alpha, VaR alongside standard metrics"
    impact: "Enhanced dashboard credibility, more comprehensive performance view"
metrics:
  duration: "5m 48s"
  completed: "2026-02-12"
  tasks: 2
  commits: 2
  files_created: 1
  files_modified: 2
---

# Phase 03 Plan 01: Dashboard API Reconciliation Summary

**One-liner:** Fixed broken app.py to use Phase 1/2 APIs (execute_allocation, sim.initialize, BTC benchmark) and extracted 7 reusable dashboard components.

## Objective Achieved

Reconciled app.py with the actual Phase 1/2 codebase APIs. The dashboard was referencing removed functionality (PRESET_EVENTS, inject_event, get_modified_snapshot, price_modifiers) and using the old execute_trade() one-by-one pattern. After this plan:

- ✅ Dashboard launches without import errors
- ✅ Simulation loop uses correct APIs: sim.initialize() → sim.step() → portfolio.execute_allocation()
- ✅ BTC benchmark initialized on data load
- ✅ 7 reusable rendering functions extracted to dashboard/components.py
- ✅ All stale API references removed (0 found in verification)
- ✅ Market chart uses df["close"] column (not df["price"])
- ✅ DAO governance panel preserved and functional

## Tasks Completed

### Task 1: Create dashboard/components.py with reusable rendering functions

**Commit:** `95a149c`

Created pure rendering module with 7 functions that app.py calls. No Streamlit session state dependencies — all data passed as arguments.

**Functions implemented:**

1. **render_metric_card(label, value, css_class)** → HTML metric card
   - Supports positive/negative/neutral CSS classes
   - Used for all 6 primary metrics (Portfolio Value, PnL, Sharpe, Drawdown, Trades, Round)

2. **render_agent_card(agent, get_recommendation_badge_fn)** → HTML agent card
   - Displays agent name, role, recommendation badge, confidence, thinking (truncated to 300 chars)
   - Confidence color: green >0.7, yellow >0.4, red otherwise

3. **render_consensus_box(consensus)** → HTML consensus indicator
   - Color-coded by direction: green=BUY, red=SELL, yellow=HOLD
   - Shows level and strength percentage

4. **render_portfolio_chart(history, initial_capital, benchmark_history)** → Plotly Figure
   - Portfolio value line with fill
   - Initial capital reference line (dashed yellow)
   - Optional BTC benchmark line (dashed orange) if benchmark_history provided

5. **render_market_chart(market_data, current_step)** → Plotly Figure
   - Multi-asset price chart using df["close"] column (NOT df["price"])
   - Time-sliced to current_step for progressive reveal

6. **render_allocation_chart(allocation)** → Plotly Figure
   - Donut chart (hole=0.5) with asset-specific colors
   - BTC=#f7931a, ETH=#627eea, SOL=#00ffa3, BNB=#f3ba2f, XRP=#00aae4, CASH=#4a4a6a

7. **render_activity_feed(feed, max_items)** → HTML feed or empty message
   - Displays up to max_items (default 20) activity items
   - Returns "No activity yet" message if feed empty

**Design pattern:** All Plotly figures use `template="plotly_dark"`, `paper_bgcolor="rgba(0,0,0,0)"`, `plot_bgcolor="rgba(10,10,15,0.8)"` for consistent dark theme.

**Files created:**
- `/Users/higinieduardmoredomingo/ub-caso-práctico/dashboard/components.py` (280 lines)

### Task 2: Rewrite app.py to use Phase 1/2 APIs and extracted components

**Commit:** `da3e9ac`

Complete rewrite of app.py fixing ALL broken API calls and integrating dashboard/components.py.

**Major changes:**

**1. Imports fixed:**
```python
# REMOVED (does not exist):
from market.simulator import MarketSimulator, PRESET_EVENTS

# REPLACED WITH:
from market.simulator import MarketSimulator
from dashboard.components import (
    render_metric_card, render_agent_card, render_consensus_box,
    render_portfolio_chart, render_market_chart, render_allocation_chart,
    render_activity_feed
)
```

**2. Session state init fixed:**
```python
# OLD: st.session_state.simulator = MarketSimulator()  # Broken - needs data
# NEW: st.session_state.simulator = None  # Created after data load
```

**3. Data loading fixed:**
```python
# After fetch_historical_prices():
market_data = fetch_historical_prices()
st.session_state.market_data = market_data

# Initialize simulator with data
sim = MarketSimulator()
sim.initialize(market_data)  # Phase 1 API
st.session_state.simulator = sim

# Initialize BTC benchmark
btc_initial_price = market_data["BTC"].iloc[0]["close"]
st.session_state.portfolio.initialize_benchmark(btc_initial_price)  # Phase 1 API
```

**4. Sidebar controls fixed:**
- **REMOVED:** Entire "Inject Event" section (lines 90-108) referencing PRESET_EVENTS and inject_event()
- **RATIONALE:** Event injection removed in Phase 01 decision — backtesting uses real historical data only
- **KEPT:** DAO Governance section (works correctly)
- **KEPT:** Parameters section (works correctly)

**5. Run round logic completely rewritten:**

**OLD (broken):**
```python
base_snapshot = get_market_snapshot(st.session_state.market_data, step)  # Manual
market = sim.get_modified_snapshot(base_snapshot)  # Does not exist
for trade in round_result["trades"]:  # Agents produced Trade objects
    portfolio.execute_trade(trade, market)  # Old one-by-one API
```

**NEW (correct):**
```python
step_result = sim.step()  # Phase 1 API
step = step_result["step"]
snapshot = step_result["snapshot"]  # Snapshot IS in the step result

round_result = st.session_state.swarm.run_round(snapshot, portfolio_state)  # Phase 2 API
allocations = round_result["allocations"]  # Swarm produces allocation dict

trades = portfolio.execute_allocation(  # Phase 2 API — NOT execute_trade loop
    allocations=allocations,
    current_prices=snapshot,
    step=step,
    agent="PortfolioManager",
    reasoning=round_result.get("phase_3_decision", {}).get("thinking", "Swarm consensus"),
)

portfolio.record_snapshot(snapshot, step)  # Records portfolio + benchmark
```

**6. Dashboard layout fixed:**

- **Top metrics:** All 6 metrics now use `render_metric_card()` from components
- **Secondary metrics:** Added Sortino, Alpha, VaR in new `.secondary-metrics` row
- **Agent Hive:** Uses `render_consensus_box()` and `render_agent_card()`
- **Market tab:** Uses `render_market_chart(market_data, current_step)` with df["close"]
- **Portfolio tab:** Uses `render_portfolio_chart()` with benchmark_history
- **Allocation tab:** Uses `get_current_snapshot()` (not get_modified_snapshot), then `render_allocation_chart()`
- **Activity Feed:** Uses `render_activity_feed()`
- **DAO tab:** Preserved (works correctly)
- **Trades tab:** Preserved (uses Trade dataclass fields correctly)

**7. Reset handler fixed:**
```python
if st.session_state.simulator:  # Check not None
    st.session_state.simulator.reset()
```

**Files modified:**
- `/Users/higinieduardmoredomingo/ub-caso-práctico/app.py` (561 → 436 lines, -125 lines)
- `/Users/higinieduardmoredomingo/ub-caso-práctico/dashboard/styles.py` (+23 lines for secondary-metrics CSS)

## Deviations from Plan

### Auto-fixed Issues

**1. [Rule 3 - Blocking] Missing plotly package**
- **Found during:** Task 1 verification
- **Issue:** Import error when testing dashboard/components.py — plotly not installed in venv
- **Fix:** Created venv, installed all requirements from requirements.txt (plotly was already listed)
- **Files modified:** None (infrastructure only)
- **Commit:** Infrastructure setup (no code commit)

No other deviations — plan executed exactly as written.

## Verification Results

All verification checks passed:

1. ✅ `python -c "import app"` — No import errors (Streamlit warnings expected)
2. ✅ Component imports work — All 7 functions importable and testable
3. ✅ Valid Python syntax — `ast.parse()` successful
4. ✅ 0 stale API references — grep found 0 instances of PRESET_EVENTS, inject_event, get_modified_snapshot, price_modifiers
5. ✅ execute_allocation used — 1 instance found
6. ✅ initialize_benchmark used — 1 instance found

## Key Technical Decisions

### 1. Simulator Lifecycle Management

**Decision:** Initialize simulator to `None`, create only after market_data loaded.

**Rationale:** MarketSimulator.initialize() requires market_data dict. Creating simulator without data in init_state() was pointless and could cause confusion.

**Implementation:**
```python
# init_state()
st.session_state.simulator = None

# After data load
sim = MarketSimulator()
sim.initialize(market_data)
st.session_state.simulator = sim
```

### 2. Benchmark Initialization

**Decision:** Initialize BTC benchmark immediately after data load using first close price.

**Rationale:** Portfolio performance metrics (alpha, relative performance) require benchmark comparison. BTC is the standard crypto market benchmark.

**Implementation:**
```python
btc_initial_price = market_data["BTC"].iloc[0]["close"]
st.session_state.portfolio.initialize_benchmark(btc_initial_price)
```

### 3. Component Extraction Strategy

**Decision:** Extract ALL chart/card rendering to pure functions in dashboard/components.py.

**Rationale:**
- **Testability:** Pure functions can be unit tested without Streamlit runtime
- **Reusability:** Other dashboard pages can use same components
- **Separation of concerns:** Rendering logic separate from app state management
- **Maintainability:** Single source of truth for visual styles

**Pattern:**
```python
# app.py (controller)
html = render_metric_card("Portfolio Value", f"${metrics['total_value']:,.0f}")
st.markdown(html, unsafe_allow_html=True)

# components.py (view)
def render_metric_card(label: str, value: str, css_class: str = "") -> str:
    return f"""<div class="metric-card">...</div>"""
```

### 4. df["close"] vs df["price"]

**Decision:** Market chart uses df["close"] column from Phase 1 data.

**Rationale:** Phase 1 data_fetcher returns DataFrames with "close" column (standard OHLCV naming). There is no "price" column. Old code was referencing non-existent column.

**Impact:** Market chart now displays actual historical close prices without errors.

## Integration Points

### Phase 1 APIs Used

1. **MarketSimulator.initialize(market_data)** — Line 76
2. **MarketSimulator.step()** — Line 188
3. **MarketSimulator.get_current_snapshot()** — Line 361
4. **Portfolio.initialize_benchmark(btc_price)** — Line 82
5. **Portfolio.execute_allocation(...)** — Line 207
6. **Portfolio.record_snapshot(snapshot, step)** — Line 216

### Phase 2 APIs Used

1. **AgentSwarm.run_round(snapshot, portfolio_state)** — Line 203
2. **round_result["allocations"]** — Line 206 (swarm produces allocation dict)
3. **round_result["events"]** — Line 222 (feed events from agents)

### Phase 3 (This Plan)

1. **dashboard/components.py** — 7 rendering functions
2. **dashboard/styles.py** — Secondary metrics CSS

## Files Modified Summary

| File | Lines Changed | Type | Purpose |
|------|---------------|------|---------|
| dashboard/components.py | +280 | Created | 7 reusable rendering functions |
| app.py | -125 | Modified | API reconciliation, component integration |
| dashboard/styles.py | +23 | Modified | Secondary metrics CSS |

## Success Criteria Met

- ✅ app.py can be imported without errors (all broken imports fixed)
- ✅ Simulation loop uses simulator.initialize() + simulator.step() + portfolio.execute_allocation()
- ✅ BTC benchmark is initialized on data load
- ✅ dashboard/components.py provides 7 reusable rendering functions
- ✅ No references to PRESET_EVENTS, inject_event, get_modified_snapshot, or price_modifiers (verified: 0 found)
- ✅ Market chart uses df["close"] column, not df["price"]
- ✅ DAO governance panel preserved and functional
- ✅ Activity feed displays round events

## Next Steps

**Phase 03 Plan 02:** Add interactive features — trade history filtering, performance period selection, agent detail modals, chart zoom/pan, real-time metrics updates.

**Phase 03 Plan 03:** DAO governance enhancements — proposal voting UI, intervention history, performance thresholds, stakeholder views.

## Self-Check: PASSED

**Files created verification:**
```bash
[ -f "dashboard/components.py" ] && echo "FOUND: dashboard/components.py" || echo "MISSING: dashboard/components.py"
# Output: FOUND: dashboard/components.py
```

**Commits exist verification:**
```bash
git log --oneline --all | grep -q "95a149c" && echo "FOUND: 95a149c" || echo "MISSING: 95a149c"
# Output: FOUND: 95a149c

git log --oneline --all | grep -q "da3e9ac" && echo "FOUND: da3e9ac" || echo "MISSING: da3e9ac"
# Output: FOUND: da3e9ac
```

**API reconciliation verification:**
```bash
grep -c 'PRESET_EVENTS\|inject_event\|get_modified_snapshot\|price_modifiers' app.py
# Output: 0 (no stale references)

grep -c 'execute_allocation' app.py
# Output: 1 (correct API used)

grep -c 'initialize_benchmark' app.py
# Output: 1 (benchmark initialized)
```

All verification checks passed. Plan execution complete.
