"""Portfolio manager with benchmark tracking and professional-grade metrics."""

import numpy as np
from dataclasses import dataclass, field
from config import INITIAL_CAPITAL, RISK_FREE_RATE, MAX_POSITION_PCT


@dataclass
class Trade:
    """
    Trade record with allocation-percentage support.

    Agents can specify target allocation percentages (e.g., allocate 20% to ETH).
    """
    step: int
    action: str  # "buy", "sell", or "rebalance"
    symbol: str
    allocation_pct: float  # target allocation percentage (e.g., 20.0 = 20%)
    amount_usd: float  # computed from allocation_pct and portfolio value
    price: float
    quantity: float
    agent: str
    reasoning: str
    date: str = ""
    vetoed: bool = False
    veto_reason: str = ""


@dataclass
class Portfolio:
    """
    Portfolio manager with BTC buy-and-hold benchmark tracking.

    Tracks positions, cash, and computes professional-grade metrics:
    - Sharpe, Sortino, Calmar ratios
    - VaR, max drawdown, volatility
    - Alpha vs BTC benchmark
    """
    cash: float = INITIAL_CAPITAL
    positions: dict = field(default_factory=dict)  # symbol -> quantity
    history: list = field(default_factory=list)  # snapshots over time
    trades: list = field(default_factory=list)
    initial_capital: float = INITIAL_CAPITAL
    benchmark_history: list = field(default_factory=list)  # BTC buy-and-hold values
    benchmark_btc_qty: float = 0.0  # BTC quantity if bought at start

    def initialize_benchmark(self, btc_price: float):
        """
        Initialize BTC buy-and-hold benchmark.

        Called once at backtest start with initial BTC price.
        Calculates how much BTC the initial capital would buy.

        Args:
            btc_price: Initial BTC price at backtest start
        """
        if btc_price > 0:
            self.benchmark_btc_qty = self.initial_capital / btc_price

    def record_benchmark(self, btc_price: float, step: int):
        """
        Record benchmark value at current step.

        Args:
            btc_price: Current BTC price
            step: Current simulation step
        """
        if self.benchmark_btc_qty > 0:
            value = self.benchmark_btc_qty * btc_price
            self.benchmark_history.append({
                "step": step,
                "value": round(value, 2),
            })

    def execute_allocation(
        self,
        allocations: dict,
        current_prices: dict,
        step: int,
        agent: str,
        reasoning: str,
    ) -> list[Trade]:
        """
        Execute allocation-percentage-based rebalancing.

        Agents specify target allocation percentages, this method generates
        and executes the trades needed to reach those targets.

        Args:
            allocations: Dict like {"BTC": 30.0, "ETH": 20.0, "CASH": 50.0}
                         Percentages must sum to 100.
            current_prices: Market snapshot with asset prices
            step: Current simulation step
            agent: Agent identifier
            reasoning: Decision reasoning

        Returns:
            List of Trade objects created
        """
        trades_created = []

        # Get current total value
        total_value = self.get_total_value(current_prices)

        # Process each asset allocation
        for symbol, target_pct in allocations.items():
            if symbol == "CASH":
                continue  # Cash is residual after allocating to assets

            # Clamp to MAX_POSITION_PCT
            clamped_pct = min(target_pct, MAX_POSITION_PCT * 100)

            # Calculate target USD value
            target_usd = total_value * (clamped_pct / 100)

            # Get current holding value
            current_qty = self.positions.get(symbol, 0)
            price = current_prices.get(symbol, {}).get("close", 0)

            if price == 0:
                continue  # Skip if price unavailable

            current_usd = current_qty * price

            # Calculate trade needed
            delta_usd = target_usd - current_usd

            if abs(delta_usd) < 100:  # Skip tiny rebalances
                continue

            if delta_usd > 0:
                # Buy
                action = "buy"
                amount_usd = min(delta_usd, self.cash)  # Can't spend more than cash
                quantity = amount_usd / price

                trade = Trade(
                    step=step,
                    action=action,
                    symbol=symbol,
                    allocation_pct=clamped_pct,
                    amount_usd=amount_usd,
                    price=price,
                    quantity=quantity,
                    agent=agent,
                    reasoning=reasoning,
                )

                # Execute
                self.cash -= amount_usd
                self.positions[symbol] = self.positions.get(symbol, 0) + quantity

            else:
                # Sell
                action = "sell"
                amount_usd = abs(delta_usd)
                quantity = min(amount_usd / price, current_qty)  # Can't sell more than we have
                amount_usd = quantity * price

                trade = Trade(
                    step=step,
                    action=action,
                    symbol=symbol,
                    allocation_pct=clamped_pct,
                    amount_usd=amount_usd,
                    price=price,
                    quantity=quantity,
                    agent=agent,
                    reasoning=reasoning,
                )

                # Execute
                self.positions[symbol] = current_qty - quantity
                self.cash += amount_usd

            self.trades.append(trade)
            trades_created.append(trade)

        return trades_created

    def execute_trade(self, trade: Trade, current_prices: dict):
        """
        Execute a single trade if not vetoed.

        Args:
            trade: Trade object to execute
            current_prices: Market snapshot with asset prices

        Returns:
            True if executed, False if vetoed
        """
        if trade.vetoed:
            self.trades.append(trade)
            return False

        if trade.action == "buy":
            cost = trade.amount_usd
            if cost > self.cash:
                cost = self.cash
                trade.amount_usd = cost
                trade.quantity = cost / trade.price if trade.price > 0 else 0

            self.cash -= cost
            self.positions[trade.symbol] = self.positions.get(trade.symbol, 0) + trade.quantity

        elif trade.action == "sell":
            current_qty = self.positions.get(trade.symbol, 0)
            sell_qty = min(trade.quantity, current_qty)
            trade.quantity = sell_qty
            trade.amount_usd = sell_qty * trade.price
            self.positions[trade.symbol] = current_qty - sell_qty
            self.cash += trade.amount_usd

        self.trades.append(trade)
        return True

    def get_total_value(self, current_prices: dict) -> float:
        """Calculate total portfolio value (positions + cash)."""
        positions_value = sum(
            qty * current_prices.get(symbol, {}).get("close", 0)
            for symbol, qty in self.positions.items()
        )
        return self.cash + positions_value

    def record_snapshot(self, current_prices: dict, step: int):
        """
        Record portfolio state at current step.

        Also records benchmark value if initialized.
        """
        total = self.get_total_value(current_prices)
        allocation = {}

        for symbol, qty in self.positions.items():
            price = current_prices.get(symbol, {}).get("close", 0)
            allocation[symbol] = round((qty * price / total) * 100, 1) if total > 0 else 0

        allocation["CASH"] = round((self.cash / total) * 100, 1) if total > 0 else 100

        self.history.append({
            "step": step,
            "total_value": round(total, 2),
            "cash": round(self.cash, 2),
            "allocation": allocation,
            "pnl": round(total - self.initial_capital, 2),
            "pnl_pct": round(((total / self.initial_capital) - 1) * 100, 2),
        })

        # Record benchmark
        btc_price = current_prices.get("BTC", {}).get("close", 0)
        if btc_price > 0:
            self.record_benchmark(btc_price, step)

    def get_metrics(self) -> dict:
        """
        Calculate professional-grade portfolio metrics.

        Returns:
            Dict with comprehensive performance metrics including:
            - Total value, PnL, PnL %
            - Sharpe, Sortino, Calmar ratios
            - Max drawdown, current drawdown, volatility
            - VaR (95%), win rate, trade counts
            - Benchmark comparison (BTC buy-and-hold)
            - Alpha (portfolio return - benchmark return)
        """
        if len(self.history) < 2:
            return {
                "total_value": self.history[-1]["total_value"] if self.history else self.initial_capital,
                "pnl": 0,
                "pnl_pct": 0,
                "sharpe": 0,
                "sortino": 0,
                "max_drawdown": 0,
                "current_drawdown": 0,
                "volatility_ann": 0,
                "var_95": 0,
                "win_rate": 0,
                "total_trades": 0,
                "vetoed_trades": 0,
                "calmar_ratio": 0,
                "benchmark_value": self.initial_capital,
                "benchmark_pnl_pct": 0,
                "alpha": 0,
            }

        values = [h["total_value"] for h in self.history]
        returns = np.diff(values) / np.array(values[:-1])

        # Remove any inf/nan values
        returns = returns[np.isfinite(returns)]

        if len(returns) < 2:
            returns = np.array([0.0])

        # Risk-free rate (daily)
        rf_daily = RISK_FREE_RATE / 365

        # Sharpe ratio (annualized, using 365 days for crypto 24/7 trading)
        mean_return = np.mean(returns)
        std_return = np.std(returns)

        if std_return > 0:
            sharpe = (mean_return - rf_daily) / std_return * np.sqrt(365)
        else:
            sharpe = 0

        # Sortino ratio (downside deviation only)
        negative_returns = returns[returns < 0]
        if len(negative_returns) > 1:
            downside_std = np.std(negative_returns)
            sortino = (mean_return - rf_daily) / downside_std * np.sqrt(365) if downside_std > 0 else 0
        else:
            sortino = sharpe  # Fallback to Sharpe if no negative returns

        # Max drawdown and current drawdown
        peak = values[0]
        max_dd = 0
        current_dd = 0

        for v in values:
            if v > peak:
                peak = v
            dd = (peak - v) / peak if peak > 0 else 0
            max_dd = max(max_dd, dd)

        # Current drawdown from peak
        current_dd = (peak - values[-1]) / peak if peak > 0 else 0

        # Annualized volatility
        volatility_ann = std_return * np.sqrt(365)

        # VaR 95% (5th percentile of returns as percentage)
        var_95 = np.percentile(returns, 5) * 100 if len(returns) > 0 else 0

        # Win rate (profitable closed trades)
        closed_trades = [t for t in self.trades if not t.vetoed and t.action == "sell"]
        if closed_trades:
            # Approximate profit: check if sell price > average buy price for that symbol
            profitable = 0
            for sell_trade in closed_trades:
                # Simple heuristic: profitable if any previous buy for this symbol had lower price
                buy_trades = [t for t in self.trades if t.symbol == sell_trade.symbol and t.action == "buy" and t.step < sell_trade.step]
                if buy_trades and sell_trade.price > min(t.price for t in buy_trades):
                    profitable += 1
            win_rate = (profitable / len(closed_trades)) * 100
        else:
            win_rate = 0

        # Calmar ratio (annualized return / max drawdown)
        final_value = values[-1]
        total_return = (final_value / self.initial_capital) - 1
        days_elapsed = len(values)
        annualized_return = ((1 + total_return) ** (365 / max(days_elapsed, 1))) - 1

        calmar_ratio = annualized_return / max_dd if max_dd > 0 else 0

        # Benchmark metrics
        benchmark_value = self.initial_capital
        benchmark_pnl_pct = 0

        if self.benchmark_history:
            benchmark_value = self.benchmark_history[-1]["value"]
            benchmark_pnl_pct = ((benchmark_value / self.initial_capital) - 1) * 100

        # Alpha (portfolio return - benchmark return)
        portfolio_pnl_pct = ((final_value / self.initial_capital) - 1) * 100
        alpha = portfolio_pnl_pct - benchmark_pnl_pct

        return {
            "total_value": round(final_value, 2),
            "pnl": round(final_value - self.initial_capital, 2),
            "pnl_pct": round(portfolio_pnl_pct, 2),
            "sharpe": round(sharpe, 2),
            "sortino": round(sortino, 2),
            "max_drawdown": round(max_dd * 100, 2),
            "current_drawdown": round(current_dd * 100, 2),
            "volatility_ann": round(volatility_ann * 100, 2),
            "var_95": round(var_95, 2),
            "win_rate": round(win_rate, 1),
            "total_trades": len(self.trades),
            "vetoed_trades": sum(1 for t in self.trades if t.vetoed),
            "calmar_ratio": round(calmar_ratio, 2),
            "benchmark_value": round(benchmark_value, 2),
            "benchmark_pnl_pct": round(benchmark_pnl_pct, 2),
            "alpha": round(alpha, 2),
        }

    def get_allocation(self, current_prices: dict) -> dict:
        """Get current allocation percentages."""
        total = self.get_total_value(current_prices)
        if total == 0:
            return {"CASH": 100}

        alloc = {}
        for symbol, qty in self.positions.items():
            price = current_prices.get(symbol, {}).get("close", 0)
            alloc[symbol] = round((qty * price / total) * 100, 1)
        alloc["CASH"] = round((self.cash / total) * 100, 1)
        return alloc

    def reset(self):
        """Reset portfolio to initial state."""
        self.cash = self.initial_capital
        self.positions = {}
        self.history = []
        self.trades = []
        self.benchmark_history = []
        self.benchmark_btc_qty = 0.0
