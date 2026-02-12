"""Portfolio manager with financial metrics."""

import numpy as np
from dataclasses import dataclass, field
from config import INITIAL_CAPITAL, RISK_FREE_RATE


@dataclass
class Trade:
    step: int
    action: str  # "buy" or "sell"
    symbol: str
    amount_usd: float
    price: float
    quantity: float
    agent: str
    reasoning: str
    vetoed: bool = False
    veto_reason: str = ""


@dataclass
class Portfolio:
    cash: float = INITIAL_CAPITAL
    positions: dict = field(default_factory=dict)  # symbol -> quantity
    history: list = field(default_factory=list)  # portfolio value over time
    trades: list = field(default_factory=list)
    initial_capital: float = INITIAL_CAPITAL

    def execute_trade(self, trade: Trade, current_prices: dict):
        """Execute a trade if not vetoed."""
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
        """Calculate total portfolio value."""
        positions_value = sum(
            qty * current_prices.get(symbol, {}).get("price", 0)
            for symbol, qty in self.positions.items()
        )
        return self.cash + positions_value

    def record_snapshot(self, current_prices: dict, step: int):
        """Record portfolio state at current step."""
        total = self.get_total_value(current_prices)
        allocation = {}
        for symbol, qty in self.positions.items():
            price = current_prices.get(symbol, {}).get("price", 0)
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

    def get_metrics(self) -> dict:
        """Calculate portfolio performance metrics."""
        if len(self.history) < 2:
            return {
                "total_value": self.history[-1]["total_value"] if self.history else self.initial_capital,
                "pnl": 0, "pnl_pct": 0, "sharpe": 0, "max_drawdown": 0,
                "win_rate": 0, "total_trades": 0,
            }

        values = [h["total_value"] for h in self.history]
        returns = np.diff(values) / values[:-1]

        # Sharpe ratio (annualized assuming daily)
        if len(returns) > 1 and np.std(returns) > 0:
            sharpe = (np.mean(returns) - RISK_FREE_RATE / 365) / np.std(returns) * np.sqrt(365)
        else:
            sharpe = 0

        # Max drawdown
        peak = values[0]
        max_dd = 0
        for v in values:
            peak = max(peak, v)
            dd = (peak - v) / peak
            max_dd = max(max_dd, dd)

        # Win rate
        profitable = sum(1 for t in self.trades if not t.vetoed and t.action == "sell" and t.amount_usd > 0)
        total_closed = sum(1 for t in self.trades if not t.vetoed and t.action == "sell")

        return {
            "total_value": round(values[-1], 2),
            "pnl": round(values[-1] - self.initial_capital, 2),
            "pnl_pct": round(((values[-1] / self.initial_capital) - 1) * 100, 2),
            "sharpe": round(sharpe, 2),
            "max_drawdown": round(max_dd * 100, 2),
            "win_rate": round((profitable / total_closed * 100) if total_closed > 0 else 0, 1),
            "total_trades": len(self.trades),
            "vetoed_trades": sum(1 for t in self.trades if t.vetoed),
        }

    def get_allocation(self, current_prices: dict) -> dict:
        """Get current allocation percentages."""
        total = self.get_total_value(current_prices)
        if total == 0:
            return {"CASH": 100}

        alloc = {}
        for symbol, qty in self.positions.items():
            price = current_prices.get(symbol, {}).get("price", 0)
            alloc[symbol] = round((qty * price / total) * 100, 1)
        alloc["CASH"] = round((self.cash / total) * 100, 1)
        return alloc

    def reset(self):
        self.cash = self.initial_capital
        self.positions = {}
        self.history = []
        self.trades = []
