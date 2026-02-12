# Phase 1: Market Engine & Portfolio Core - Context

**Gathered:** 2026-02-12
**Status:** Ready for planning

<domain>
## Phase Boundary

Working market data pipeline and portfolio tracker for backtesting. Fetches 5 years of historical daily crypto data for 5 assets, provides a configurable market simulator with time-stepping, and tracks portfolio performance with financial metrics. This is the foundation for agent consumption (Phase 2) and dashboard display (Phase 3).

</domain>

<decisions>
## Implementation Decisions

### Data source & assets
- Track top 5 cryptos by market cap: BTC, ETH, SOL, BNB, XRP
- 5 years of historical data (daily candles)
- Real CoinGecko API only — no bundled fallback
- Include volume data alongside prices (OHLCV)
- This is a backtesting tool on real historical data, not a live trading simulation

### Market simulation behavior
- Configurable step size (daily, weekly, etc.) — user controls from dashboard
- Auto-run mode with pause capability — simulation runs automatically, can be paused to inspect agent decisions
- User picks backtest start date from the dashboard
- No event injection — backtesting uses real historical data only; injecting artificial events would adulterate the data
- Deferred: synthetic data mode with event injection could be a future phase

### Portfolio metrics & starting state
- Start with cash only, custom amount configurable from dashboard
- Agents decide all initial allocations — no pre-set positions
- Track BTC buy-and-hold as benchmark to compare agent performance against

### Data structures for agents
- Agents specify direction + allocation percentages (e.g., "allocate 20% to ETH")
- Include volume data in market context passed to agents

### Claude's Discretion
- Portfolio metrics selection — Claude picks appropriate set for Fintech Master's audience (at minimum: PnL, Sharpe ratio, max drawdown; expand with volatility, VaR, win rate if appropriate)
- Market context window size per decision step — Claude determines optimal rolling window vs full history tradeoff
- Whether to include pre-computed technical indicators (moving averages, RSI, etc.) alongside raw data — Claude decides based on what gives agents the best signal
- Default starting capital amount

</decisions>

<specifics>
## Specific Ideas

- Backtesting focus: "We want to see what recommendations this agent swarm would have given us with real data" — analytical tool, not a toy
- Benchmark comparison: agents vs simply holding BTC — this is the key performance question for the demo
- Audience is Fintech Master's participants — metrics should be professional-grade

</specifics>

<deferred>
## Deferred Ideas

- Synthetic data mode with event injection (crash, rally, black swan) — useful for sandbox/demo mode but doesn't belong in historical backtesting
- Additional asset classes beyond crypto
- Live real-time data feed (as opposed to historical replay)

</deferred>

---

*Phase: 01-market-engine-portfolio-core*
*Context gathered: 2026-02-12*
