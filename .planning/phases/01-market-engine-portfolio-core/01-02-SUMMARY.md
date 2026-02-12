---
phase: 01-market-engine-portfolio-core
plan: 02
subsystem: market, portfolio
tags: [simulator, portfolio, benchmark, metrics, historical-replay, sharpe, sortino, var, calmar]

# Dependency graph
requires: ["01-01"]
provides:
  - Pure historical replay simulator with daily/weekly stepping
  - Portfolio manager with BTC buy-and-hold benchmark tracking
  - Allocation-percentage-based trading for agents
  - Professional-grade metrics: Sharpe, Sortino, Calmar, VaR, volatility, alpha
affects: [03-agents, 04-dashboard]

# Tech tracking
tech-stack:
  added: []
  patterns: [allocation-percentage-trading, benchmark-tracking, risk-metrics, annualized-calculations]

key-files:
  created: []
  modified:
    - market/simulator.py
    - portfolio/portfolio.py

key-decisions:
  - "Remove ALL event injection code - backtesting uses real historical data only"
  - "Support daily and weekly step sizes for simulation speed control"
  - "BTC buy-and-hold benchmark for performance comparison"
  - "Agents specify allocation percentages, not absolute quantities"
  - "Use 365 days for annualization (crypto trades 24/7)"
  - "Professional metrics for Fintech Master's audience: Sharpe, Sortino, Calmar, VaR, alpha"

patterns-established:
  - "MarketSimulator: time-stepper over real data with configurable step size and start date offset"
  - "Portfolio.execute_allocation: converts percentage allocations to trades with MAX_POSITION_PCT clamping"
  - "Portfolio.get_metrics: comprehensive risk/return metrics with benchmark comparison"
  - "All snapshot access uses 'close' key (not 'price') from data_fetcher schema"
  - "Benchmark initialized once at start, recorded every step alongside portfolio"

# Metrics
duration: 123s
completed: 2026-02-12
---

# Phase 01 Plan 02: Market Simulator & Portfolio Manager Summary

**Pure historical replay engine with BTC benchmark tracking and professional-grade metrics (Sharpe, Sortino, Calmar, VaR, alpha)**

## Performance

- **Duration:** 2 min 3 sec
- **Started:** 2026-02-12T18:40:18Z
- **Completed:** 2026-02-12T18:42:21Z
- **Tasks:** 2
- **Files modified:** 2

## Accomplishments

- Simulator rewritten as clean historical replay engine (no event injection)
- Portfolio supports BTC buy-and-hold benchmark for performance comparison
- Allocation-percentage-based trading for agent consumption
- Professional metrics: Sharpe, Sortino, Calmar, VaR, max drawdown, volatility, alpha
- Daily and weekly step sizes for simulation speed control
- Start date offset for user-selected backtest periods

## Task Commits

Each task was committed atomically:

1. **Task 1: Rewrite market/simulator.py as pure historical replay engine** - `89fe2a9` (feat)
   - Removed ALL event injection code (MarketEvent, PRESET_EVENTS, inject_event)
   - Clean time-stepper with daily/weekly step sizes
   - Start date offset support for user-selected backtest start
   - Progress tracking with percentage and current date
   - No artificial events - real historical data only

2. **Task 2: Rewrite portfolio/portfolio.py with benchmark tracking and professional metrics** - `a14272a` (feat)
   - BTC buy-and-hold benchmark tracking (initialize_benchmark, record_benchmark)
   - Allocation-percentage-based trading (execute_allocation method)
   - Professional metrics: Sharpe, Sortino, Calmar, VaR, volatility, alpha
   - Max drawdown and current drawdown tracking
   - Alpha calculation: portfolio return - benchmark return
   - All snapshot access uses 'close' key from data_fetcher

## Files Created/Modified

- `market/simulator.py` - Pure historical replay engine with time-stepping and progress tracking
- `portfolio/portfolio.py` - Portfolio manager with benchmark tracking and professional-grade metrics

## Decisions Made

- **No event injection:** Completely removed event injection per user decision - "No event injection — backtesting uses real historical data only; injecting artificial events would adulterate the data"
- **Step sizes:** Support daily and weekly stepping for simulation speed control from dashboard
- **BTC benchmark:** Track BTC buy-and-hold alongside portfolio for performance comparison
- **Allocation percentages:** Agents specify target allocation percentages (e.g., "allocate 20% to ETH"), portfolio converts to trades
- **365-day annualization:** Use 365 days for Sharpe/Sortino/volatility calculations since crypto trades 24/7
- **Professional metrics:** Fintech Master's audience needs Sharpe, Sortino, Calmar, VaR, alpha - not just basic PnL

## Deviations from Plan

None - plan executed exactly as written

## Issues Encountered

None

## User Setup Required

None - pure data processing layer

## Next Phase Readiness

**Ready for Phase 1 Plan 3 (Agent Integration):**
- MarketSimulator provides clean time-stepping API
- Portfolio.execute_allocation ready for agent allocation decisions
- get_current_snapshot provides market state for agent prompts
- get_context_window (from 01-01) provides agent decision context

**Ready for Phase 2 (Agent Swarm):**
- Allocation-percentage-based trading interface defined
- Benchmark tracking enables agent performance evaluation
- Professional metrics provide comprehensive agent assessment

**Ready for Phase 3 (Dashboard):**
- Progress tracking (get_progress) for UI progress bars
- Step size configuration (daily/weekly) for user control
- Start date offset for custom backtest periods
- Comprehensive metrics dict for dashboard display
- Benchmark comparison for UI charting

## Self-Check: PASSED

**Files modified:**
```bash
[ -f "market/simulator.py" ] && echo "FOUND: market/simulator.py" || echo "MISSING: market/simulator.py"
# FOUND: market/simulator.py
[ -f "portfolio/portfolio.py" ] && echo "FOUND: portfolio/portfolio.py" || echo "MISSING: portfolio/portfolio.py"
# FOUND: portfolio/portfolio.py
```

**Commits exist:**
```bash
git log --oneline --all | grep -q "89fe2a9" && echo "FOUND: 89fe2a9" || echo "MISSING: 89fe2a9"
# FOUND: 89fe2a9
git log --oneline --all | grep -q "a14272a" && echo "FOUND: a14272a" || echo "MISSING: a14272a"
# FOUND: a14272a
```

**Verification:**
```bash
# Simulator has no event injection code
python -c "from market.simulator import MarketSimulator; import inspect; source = inspect.getsource(MarketSimulator); assert 'inject_event' not in source; print('Clean')"
# Clean

# Portfolio has benchmark tracking
python -c "from portfolio.portfolio import Portfolio; p = Portfolio(); p.initialize_benchmark(50000); assert p.benchmark_btc_qty == 20.0; print('Benchmark OK')"
# Benchmark OK

# Portfolio has all professional metrics
python -c "from portfolio.portfolio import Portfolio; m = Portfolio().get_metrics(); required = ['sharpe', 'sortino', 'calmar_ratio', 'var_95', 'volatility_ann', 'alpha']; assert all(k in m for k in required); print('Metrics OK')"
# Metrics OK
```

---
*Phase: 01-market-engine-portfolio-core*
*Completed: 2026-02-12*
