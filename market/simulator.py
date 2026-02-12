"""Market simulator - pure historical data replay engine."""

from dataclasses import dataclass
import pandas as pd

from config import DEFAULT_STEP_SIZE, STEP_SIZE_OPTIONS
from market.data_fetcher import get_market_snapshot


@dataclass
class MarketSimulator:
    """
    Pure historical replay simulator with configurable step size.

    No event injection - uses real historical data only.
    Supports daily and weekly step sizes.
    """
    market_data: dict[str, pd.DataFrame] | None = None
    current_step: int = 0
    step_size: str = DEFAULT_STEP_SIZE
    start_offset: int = 0

    @property
    def max_steps(self) -> int:
        """Maximum steps based on shortest DataFrame length."""
        if not self.market_data:
            return 0
        return min(len(df) for df in self.market_data.values())

    def initialize(self, market_data: dict[str, pd.DataFrame], start_date: str | None = None):
        """
        Initialize simulator with market data.

        Args:
            market_data: Dict of DataFrames keyed by asset label (BTC, ETH, etc.)
            start_date: Optional start date as "YYYY-MM-DD" string
        """
        self.market_data = market_data

        # Find start offset if start_date provided
        if start_date:
            self.start_offset = self._find_date_offset(start_date)
        else:
            self.start_offset = 0

        self.current_step = self.start_offset

    def _find_date_offset(self, target_date: str) -> int:
        """Find the closest row index matching target_date across all assets."""
        if not self.market_data:
            return 0

        # Convert target to date object for comparison
        target = pd.to_datetime(target_date).date()

        # Find closest index in first DataFrame
        first_df = next(iter(self.market_data.values()))
        dates = first_df["date"].values

        # Find closest date index
        for idx, date in enumerate(dates):
            if pd.to_datetime(date).date() >= target:
                return idx

        # If target is beyond data, return last valid index
        return len(first_df) - 1

    def step(self) -> dict:
        """
        Advance simulation by one step.

        Returns:
            Dict with step, snapshot, and is_finished flag
        """
        # Advance step based on step size
        step_increment = 7 if self.step_size == "weekly" else 1
        self.current_step = min(self.current_step + step_increment, self.max_steps - 1)

        # Get market snapshot at current step
        snapshot = get_market_snapshot(self.market_data, self.current_step)

        is_finished = self.current_step >= self.max_steps - 1

        return {
            "step": self.current_step,
            "snapshot": snapshot,
            "is_finished": is_finished,
        }

    def get_current_snapshot(self) -> dict:
        """Get market snapshot at current step without advancing."""
        if not self.market_data:
            return {}
        return get_market_snapshot(self.market_data, self.current_step)

    def get_progress(self) -> dict:
        """
        Get current simulation progress.

        Returns:
            Dict with step counts, progress percentage, current date, and step size
        """
        if not self.market_data:
            return {
                "current_step": 0,
                "total_steps": 0,
                "progress_pct": 0.0,
                "current_date": "",
                "step_size": self.step_size,
            }

        total_range = max(1, self.max_steps - self.start_offset)
        progress_pct = round((self.current_step - self.start_offset) / total_range * 100, 1)

        # Get current date from snapshot
        snapshot = self.get_current_snapshot()
        current_date = ""
        if snapshot:
            first_asset = next(iter(snapshot.values()))
            current_date = first_asset.get("date", "")

        return {
            "current_step": self.current_step,
            "total_steps": self.max_steps,
            "progress_pct": progress_pct,
            "current_date": current_date,
            "step_size": self.step_size,
        }

    def reset(self):
        """Reset simulation to start offset."""
        self.current_step = self.start_offset

    def set_step_size(self, size: str):
        """
        Set simulation step size.

        Args:
            size: "daily" or "weekly"

        Raises:
            ValueError: If size is not in STEP_SIZE_OPTIONS
        """
        if size not in STEP_SIZE_OPTIONS:
            raise ValueError(f"Invalid step size: {size}. Must be one of {STEP_SIZE_OPTIONS}")
        self.step_size = size
