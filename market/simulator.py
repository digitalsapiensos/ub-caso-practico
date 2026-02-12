"""Market simulator with event injection."""

import random
from dataclasses import dataclass, field


@dataclass
class MarketEvent:
    name: str
    description: str
    impact: dict[str, float]  # symbol -> multiplier (e.g. 0.9 = -10%)
    event_type: str  # "crash", "rally", "regulation", "hack", "adoption"


PRESET_EVENTS = {
    "flash_crash": MarketEvent(
        name="Flash Crash",
        description="Sudden market-wide sell-off triggered by leveraged liquidations",
        impact={"BTC": 0.88, "ETH": 0.85, "SOL": 0.80},
        event_type="crash",
    ),
    "bull_rally": MarketEvent(
        name="Bull Rally",
        description="Institutional buying wave drives prices up sharply",
        impact={"BTC": 1.15, "ETH": 1.20, "SOL": 1.25},
        event_type="rally",
    ),
    "regulation_fud": MarketEvent(
        name="Regulation FUD",
        description="Major country announces crypto trading restrictions",
        impact={"BTC": 0.93, "ETH": 0.90, "SOL": 0.87},
        event_type="regulation",
    ),
    "eth_upgrade": MarketEvent(
        name="Ethereum Upgrade",
        description="Successful Ethereum network upgrade boosts confidence",
        impact={"BTC": 1.02, "ETH": 1.18, "SOL": 1.05},
        event_type="adoption",
    ),
    "exchange_hack": MarketEvent(
        name="Exchange Hack",
        description="Major exchange reports security breach, $500M stolen",
        impact={"BTC": 0.92, "ETH": 0.90, "SOL": 0.85},
        event_type="hack",
    ),
    "btc_etf_approval": MarketEvent(
        name="BTC ETF Approved",
        description="SEC approves new Bitcoin spot ETF, institutional floodgates open",
        impact={"BTC": 1.22, "ETH": 1.10, "SOL": 1.08},
        event_type="adoption",
    ),
    "stablecoin_depeg": MarketEvent(
        name="Stablecoin De-peg",
        description="Major stablecoin loses its peg, contagion fears spread",
        impact={"BTC": 0.90, "ETH": 0.87, "SOL": 0.82},
        event_type="crash",
    ),
    "whale_dump": MarketEvent(
        name="Whale Dump",
        description="Large holder dumps 10,000 BTC on market",
        impact={"BTC": 0.91, "ETH": 0.94, "SOL": 0.93},
        event_type="crash",
    ),
}


@dataclass
class MarketSimulator:
    current_step: int = 0
    max_steps: int = 60
    active_events: list = field(default_factory=list)
    event_history: list = field(default_factory=list)
    price_modifiers: dict = field(default_factory=lambda: {"BTC": 1.0, "ETH": 1.0, "SOL": 1.0})

    def step(self) -> dict:
        """Advance one simulation step."""
        self.current_step += 1
        step_events = []

        # Random event chance (5% per step)
        if random.random() < 0.05 and self.current_step > 3:
            event_key = random.choice(list(PRESET_EVENTS.keys()))
            event = PRESET_EVENTS[event_key]
            self.inject_event(event)
            step_events.append(event)

        return {
            "step": self.current_step,
            "events": step_events,
            "modifiers": dict(self.price_modifiers),
        }

    def inject_event(self, event: MarketEvent):
        """Inject a market event that modifies prices."""
        for symbol, multiplier in event.impact.items():
            self.price_modifiers[symbol] *= multiplier
        self.active_events.append(event)
        self.event_history.append({
            "step": self.current_step,
            "event": event,
        })

    def get_modified_snapshot(self, base_snapshot: dict) -> dict:
        """Apply price modifiers to base market snapshot."""
        modified = {}
        for symbol, data in base_snapshot.items():
            mod = dict(data)
            modifier = self.price_modifiers.get(symbol, 1.0)
            mod["price"] = round(data["price"] * modifier, 2)
            mod["price_modifier"] = round((modifier - 1) * 100, 2)
            modified[symbol] = mod
        return modified

    def reset(self):
        self.current_step = 0
        self.active_events = []
        self.event_history = []
        self.price_modifiers = {"BTC": 1.0, "ETH": 1.0, "SOL": 1.0}
