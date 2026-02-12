"""Reusable dashboard rendering functions for AutoHedge DAO.

This module provides pure rendering logic for charts and UI components.
No Streamlit session state access - all data passed as arguments.
"""

import plotly.graph_objects as go


def render_metric_card(label: str, value: str, css_class: str = "") -> str:
    """Render a metric card as HTML string.

    Args:
        label: Metric name (e.g., "Portfolio Value")
        value: Display value (e.g., "$100,000")
        css_class: Optional CSS class (positive, negative, neutral)

    Returns:
        HTML string with metric-card class
    """
    value_class = f"value {css_class}" if css_class else "value"
    return f"""
    <div class="metric-card">
        <div class="label">{label}</div>
        <div class="{value_class}">{value}</div>
    </div>
    """


def render_agent_card(agent: dict, get_recommendation_badge_fn) -> str:
    """Render an agent card as HTML string.

    Args:
        agent: Agent state dict with keys: name, emoji, role, recommendation, confidence, thinking
        get_recommendation_badge_fn: Function to generate recommendation badge HTML

    Returns:
        HTML string with agent-card class
    """
    # Truncate thinking to 300 chars
    thinking = agent["thinking"]
    if len(thinking) > 300:
        thinking = thinking[:300] + "..."

    # Compute confidence color
    confidence = agent["confidence"]
    if confidence > 0.7:
        conf_color = "#00ff88"
    elif confidence > 0.4:
        conf_color = "#ffaa00"
    else:
        conf_color = "#ff4444"

    badge = get_recommendation_badge_fn(agent["recommendation"])

    return f"""
    <div class="agent-card">
        <div style="display: flex; justify-content: space-between; align-items: center;">
            <div>
                <span class="agent-name">{agent['emoji']} {agent['name']}</span>
                <span class="agent-role"> — {agent['role']}</span>
            </div>
            <div>{badge}</div>
        </div>
        <div style="margin-top: 0.3rem;">
            <span style="color: {conf_color}; font-size: 0.8rem;">
                Confidence: {confidence:.0%}
            </span>
        </div>
        <div class="agent-thinking">{thinking}</div>
    </div>
    """


def render_consensus_box(consensus: dict) -> str:
    """Render consensus indicator box as HTML string.

    Args:
        consensus: Dict with keys: direction, level, strength

    Returns:
        HTML string with consensus-box class
    """
    level = consensus.get("level", "Waiting...")
    strength = consensus.get("strength", 0)

    # Determine color based on level
    if "BUY" in level.upper():
        color = "#00ff88"
    elif "SELL" in level.upper():
        color = "#ff4444"
    else:
        color = "#ffaa00"

    return f"""
    <div class="consensus-box" style="border-color: {color};">
        <div style="font-size: 0.75rem; color: #8892b0; text-transform: uppercase;">Consensus</div>
        <div style="font-size: 1.3rem; font-weight: bold; color: {color};">{level}</div>
        <div style="font-size: 0.8rem; color: #8892b0;">Strength: {strength:.0%}</div>
    </div>
    """


def render_portfolio_chart(
    history: list[dict],
    initial_capital: float,
    benchmark_history: list[dict] | None = None
) -> go.Figure:
    """Render portfolio value chart with benchmark comparison.

    Args:
        history: List of portfolio snapshots, each with "total_value" key
        initial_capital: Starting capital for reference line
        benchmark_history: Optional benchmark history, each with "value" key

    Returns:
        Plotly Figure object
    """
    fig = go.Figure()

    # Portfolio value line
    fig.add_trace(go.Scatter(
        x=list(range(len(history))),
        y=[h["total_value"] for h in history],
        name="Portfolio Value",
        fill="tozeroy",
        fillcolor="rgba(0, 212, 255, 0.1)",
        line=dict(color="#00d4ff", width=2),
    ))

    # Initial capital reference line
    fig.add_hline(
        y=initial_capital,
        line_dash="dash",
        line_color="#ffaa00",
        annotation_text="Initial Capital",
    )

    # BTC benchmark line if provided
    if benchmark_history:
        fig.add_trace(go.Scatter(
            x=list(range(len(benchmark_history))),
            y=[h["value"] for h in benchmark_history],
            name="BTC Benchmark",
            line=dict(color="#f7931a", width=2, dash="dash"),
        ))

    fig.update_layout(
        template="plotly_dark",
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(10,10,15,0.8)",
        height=350,
        margin=dict(l=10, r=10, t=30, b=10),
        yaxis_title="Value (USD)",
        xaxis_title="Round",
        legend=dict(orientation="h", y=1.1),
    )

    return fig


def render_market_chart(market_data: dict, current_step: int) -> go.Figure:
    """Render multi-asset market price chart.

    Args:
        market_data: Dict mapping symbol -> DataFrame with "close" column
        current_step: Current simulation step for time slicing

    Returns:
        Plotly Figure object
    """
    fig = go.Figure()

    # Determine step range
    if not market_data:
        return fig

    first_df = list(market_data.values())[0]
    step = current_step if current_step > 0 else len(first_df)

    # Add trace for each asset
    for symbol, df in market_data.items():
        display_df = df.iloc[:step] if step < len(df) else df

        fig.add_trace(go.Scatter(
            x=display_df["date"],
            y=display_df["close"],  # Use "close" column, NOT "price"
            name=symbol,
            mode="lines",
            line=dict(width=2),
        ))

    fig.update_layout(
        template="plotly_dark",
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(10,10,15,0.8)",
        height=350,
        margin=dict(l=10, r=10, t=30, b=10),
        legend=dict(orientation="h", y=1.1),
        yaxis_title="Price (USD)",
        xaxis_title="",
    )

    return fig


def render_allocation_chart(allocation: dict) -> go.Figure:
    """Render current portfolio allocation as donut chart.

    Args:
        allocation: Dict mapping symbol -> percentage value

    Returns:
        Plotly Figure object
    """
    # Asset color mapping
    color_map = {
        "BTC": "#f7931a",
        "ETH": "#627eea",
        "SOL": "#00ffa3",
        "BNB": "#f3ba2f",
        "XRP": "#00aae4",
        "CASH": "#4a4a6a",
    }

    labels = list(allocation.keys())
    values = list(allocation.values())
    colors = [color_map.get(label, "#00d4ff") for label in labels]

    fig = go.Figure(data=[go.Pie(
        labels=labels,
        values=values,
        hole=0.5,
        marker_colors=colors,
        textinfo="label+percent",
        textfont_size=12,
    )])

    fig.update_layout(
        template="plotly_dark",
        paper_bgcolor="rgba(0,0,0,0)",
        height=350,
        margin=dict(l=10, r=10, t=30, b=10),
        showlegend=False,
    )

    return fig


def render_activity_feed(feed: list[dict], max_items: int = 20) -> str:
    """Render activity feed as HTML string.

    Args:
        feed: List of activity items, each with type, message, time keys
        max_items: Maximum number of items to display

    Returns:
        HTML string with feed-item divs or empty message
    """
    if not feed:
        return """
        <p style="color: #4a4a6a; text-align: center; padding: 2rem;">
            No activity yet — run a round to see agents in action
        </p>
        """

    html_parts = []
    for item in feed[:max_items]:
        css_class = item.get("type", "analysis")
        ts = item.get("time", "")
        msg = item["message"]

        html_parts.append(f"""
        <div class="feed-item {css_class}">
            <span style="color:#4a4a6a;font-size:0.7rem;">{ts}</span><br>
            {msg}
        </div>
        """)

    return "".join(html_parts)
