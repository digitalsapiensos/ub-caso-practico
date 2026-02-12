"""Base agent with Gemini LLM integration."""

import json
import warnings
warnings.filterwarnings("ignore", category=FutureWarning)

import google.generativeai as genai
from config import GEMINI_API_KEY, AGENT_MODEL, AGENT_TEMPERATURE

genai.configure(api_key=GEMINI_API_KEY)


class BaseAgent:
    def __init__(self, name: str, role: str, personality: str, emoji: str):
        self.name = name
        self.role = role
        self.personality = personality
        self.emoji = emoji
        self.model = genai.GenerativeModel(AGENT_MODEL)
        self.last_analysis = None
        self.history = []

    def analyze(self, market_snapshot: dict, portfolio_state: dict,
                other_agents_views: list[dict] | None = None, extra_context: str = "") -> dict:
        """Call Gemini to analyze market and produce structured recommendation."""

        prompt = self._build_prompt(market_snapshot, portfolio_state, other_agents_views, extra_context)

        try:
            response = self.model.generate_content(
                prompt,
                generation_config=genai.types.GenerationConfig(
                    temperature=AGENT_TEMPERATURE,
                    max_output_tokens=1024,
                ),
            )
            raw_text = response.text
            analysis = self._parse_response(raw_text)
            analysis["raw_reasoning"] = raw_text
            analysis["agent"] = self.name
            analysis["role"] = self.role
            analysis["emoji"] = self.emoji

        except Exception as e:
            analysis = {
                "agent": self.name,
                "role": self.role,
                "emoji": self.emoji,
                "thinking": f"Error connecting to Gemini: {str(e)}",
                "recommendation": "hold",
                "confidence": 0.5,
                "targets": {},
                "risk_assessment": "Unable to assess — API error",
                "raw_reasoning": f"API Error: {str(e)}",
            }

        self.last_analysis = analysis
        self.history.append(analysis)
        return analysis

    def _build_prompt(self, market: dict, portfolio: dict,
                      others: list[dict] | None = None, extra: str = "") -> str:
        """Build the analysis prompt — overridden by subclasses."""
        raise NotImplementedError

    def _parse_response(self, text: str) -> dict:
        """Parse LLM response into structured format."""
        try:
            start = text.find("{")
            end = text.rfind("}") + 1
            if start >= 0 and end > start:
                return json.loads(text[start:end])
        except json.JSONDecodeError:
            pass

        return {
            "thinking": text[:500],
            "recommendation": self._extract_recommendation(text),
            "confidence": 0.6,
            "targets": {},
            "risk_assessment": "See full reasoning",
        }

    def _extract_recommendation(self, text: str) -> str:
        text_lower = text.lower()
        if "strong buy" in text_lower or "aggressively buy" in text_lower:
            return "strong_buy"
        if "buy" in text_lower:
            return "buy"
        if "strong sell" in text_lower or "aggressively sell" in text_lower:
            return "strong_sell"
        if "sell" in text_lower:
            return "sell"
        return "hold"

    def _format_market(self, market: dict) -> str:
        """
        Format market snapshot for agent prompts.

        Uses Phase 1 snapshot keys: close, returns_1d, volatility_7d, volatility_30d,
        rsi, trend, trend_long, macd, macd_signal, sma_7, sma_30, sma_200.
        """
        lines = []
        for symbol, data in market.items():
            lines.append(
                f"  {symbol}: ${data['close']:,.2f} | "
                f"1d: {data['returns_1d']:+.1f}% | "
                f"Vol7d: {data['volatility_7d']:.1f}% | "
                f"RSI: {data['rsi']:.0f} | "
                f"Trend: {data['trend']}"
            )
        return "\n".join(lines)

    def _format_portfolio(self, portfolio: dict) -> str:
        """
        Format portfolio state for agent prompts.

        Displays professional metrics from Portfolio.get_metrics():
        total_value, pnl_pct, cash, sharpe, max_drawdown, alpha.
        """
        return (
            f"  Total Value: ${portfolio.get('total_value', 0):,.2f}\n"
            f"  PnL: {portfolio.get('pnl_pct', 0):+.1f}%\n"
            f"  Cash: ${portfolio.get('cash', 0):,.2f}\n"
            f"  Sharpe: {portfolio.get('sharpe', 0):.2f}\n"
            f"  Max Drawdown: {portfolio.get('max_drawdown', 0):.1f}%\n"
            f"  Alpha vs BTC: {portfolio.get('alpha', 0):+.1f}%"
        )

    def _format_others(self, others: list[dict]) -> str:
        if not others:
            return "No other agent views available yet."
        lines = []
        for view in others:
            lines.append(
                f"  [{view.get('emoji', '')} {view.get('agent', 'Unknown')}]: "
                f"{view.get('recommendation', 'N/A')} "
                f"(confidence: {view.get('confidence', 0):.0%})\n"
                f"    Reasoning: {view.get('thinking', 'N/A')[:200]}"
            )
        return "\n".join(lines)
