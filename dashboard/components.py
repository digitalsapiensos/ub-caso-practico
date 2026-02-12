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


def render_hive_visualization(agent_states: list[dict], consensus: dict | None = None) -> go.Figure:
    """Render agent hive as a node graph visualization.

    Args:
        agent_states: List of agent dicts with name, emoji, role, recommendation, confidence
        consensus: Optional consensus dict with level and strength

    Returns:
        Plotly Figure with diamond-pattern node layout
    """
    # Node positions: diamond pattern (normalized 0-1 coordinates)
    positions = {
        "Macro": (0.5, 1.0),
        "Quant": (1.0, 0.5),
        "Risk": (0.5, 0.0),
        "PM": (0.0, 0.5),
    }

    # Color mapping by recommendation
    rec_colors = {
        "buy": "#00ff88",
        "sell": "#ff4444",
        "hold": "#ffaa00",
        "veto": "#ff0000",
    }

    # Build node data
    x_nodes = []
    y_nodes = []
    texts = []
    colors = []
    sizes = []

    for agent in agent_states:
        role = agent["role"]
        if role in positions:
            x, y = positions[role]
            x_nodes.append(x)
            y_nodes.append(y)

            rec = agent.get("recommendation", "hold").lower()
            color = rec_colors.get(rec, "#ffaa00")
            colors.append(color)
            sizes.append(60)

            # Node text: emoji + name + recommendation
            text = f"{agent['emoji']} {agent['name']}<br>{rec.upper()}"
            texts.append(text)

    # Build edge lines
    # All 4 nodes connected: Macro-Quant, Macro-PM, Quant-Risk, Risk-PM, Macro-Risk, Quant-PM
    # 6 edges total for a complete graph
    role_to_idx = {agent["role"]: i for i, agent in enumerate(agent_states) if agent["role"] in positions}

    x_edges = []
    y_edges = []
    edge_colors = []

    # Define all edges (complete graph)
    edge_pairs = [
        ("Macro", "Quant"),
        ("Macro", "PM"),
        ("Macro", "Risk"),
        ("Quant", "Risk"),
        ("Quant", "PM"),
        ("Risk", "PM"),
    ]

    for role1, role2 in edge_pairs:
        if role1 in role_to_idx and role2 in role_to_idx:
            idx1 = role_to_idx[role1]
            idx2 = role_to_idx[role2]

            x1, y1 = positions[role1]
            x2, y2 = positions[role2]

            # Determine edge color based on agreement
            rec1 = agent_states[idx1].get("recommendation", "hold").lower()
            rec2 = agent_states[idx2].get("recommendation", "hold").lower()

            if "veto" in rec1 or "veto" in rec2:
                edge_color = "#ff0000"
            elif rec1 == rec2:
                edge_color = "#00ff88"
            else:
                edge_color = "#4a4a6a"

            # Add line segment (with None to separate)
            x_edges.extend([x1, x2, None])
            y_edges.extend([y1, y2, None])
            edge_colors.append(edge_color)

    # Create figure
    fig = go.Figure()

    # Add edges
    fig.add_trace(go.Scatter(
        x=x_edges,
        y=y_edges,
        mode="lines",
        line=dict(color="#4a4a6a", width=1),
        hoverinfo="skip",
        showlegend=False,
    ))

    # Add nodes
    fig.add_trace(go.Scatter(
        x=x_nodes,
        y=y_nodes,
        mode="markers+text",
        marker=dict(
            size=sizes,
            color=colors,
            line=dict(color="#1a1a2e", width=2),
        ),
        text=texts,
        textposition="middle center",
        textfont=dict(size=10, color="#1a1a2e"),
        hoverinfo="text",
        showlegend=False,
    ))

    # Add consensus annotation at center
    if consensus:
        level = consensus.get("level", "")
        strength = consensus.get("strength", 0)
        fig.add_annotation(
            x=0.5,
            y=0.5,
            text=f"{level}<br>{strength:.0%}",
            showarrow=False,
            font=dict(size=11, color="#8892b0"),
            bgcolor="rgba(26, 26, 46, 0.9)",
            bordercolor="#1e3a5f",
            borderwidth=1,
        )

    # Layout
    fig.update_layout(
        template="plotly_dark",
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        height=300,
        margin=dict(l=10, r=10, t=10, b=10),
        xaxis=dict(visible=False, range=[-0.2, 1.2]),
        yaxis=dict(visible=False, range=[-0.2, 1.2]),
    )

    return fig


def render_market_chart_with_indicators(
    market_data: dict,
    current_step: int,
    selected_asset: str = "BTC"
) -> go.Figure:
    """Render single-asset market chart with SMA indicators.

    Args:
        market_data: Dict mapping symbol -> DataFrame
        current_step: Current simulation step
        selected_asset: Asset to display

    Returns:
        Plotly Figure with price and SMA overlays
    """
    fig = go.Figure()

    if selected_asset not in market_data:
        return fig

    df = market_data[selected_asset]
    step = current_step if current_step > 0 else len(df)
    display_df = df.iloc[:step] if step < len(df) else df

    # Asset colors
    asset_colors = {
        "BTC": "#f7931a",
        "ETH": "#627eea",
        "SOL": "#00ffa3",
        "BNB": "#f3ba2f",
        "XRP": "#00aae4",
    }
    color = asset_colors.get(selected_asset, "#00d4ff")

    # Main price line
    fig.add_trace(go.Scatter(
        x=display_df["date"],
        y=display_df["close"],
        name=f"{selected_asset} Price",
        line=dict(color=color, width=2),
    ))

    # SMA-7 overlay
    if "sma_7" in display_df.columns:
        fig.add_trace(go.Scatter(
            x=display_df["date"],
            y=display_df["sma_7"],
            name="SMA-7",
            line=dict(color="#ffaa00", width=1, dash="dash"),
        ))

    # SMA-30 overlay
    if "sma_30" in display_df.columns:
        fig.add_trace(go.Scatter(
            x=display_df["date"],
            y=display_df["sma_30"],
            name="SMA-30",
            line=dict(color="#ff6600", width=1, dash="dash"),
        ))

    # Layout with range selector
    fig.update_layout(
        template="plotly_dark",
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(10,10,15,0.8)",
        height=350,
        margin=dict(l=10, r=10, t=30, b=10),
        legend=dict(orientation="h", y=1.1),
        yaxis_title="Price (USD)",
        xaxis=dict(
            rangeselector=dict(
                buttons=list([
                    dict(count=7, label="7d", step="day", stepmode="backward"),
                    dict(count=30, label="30d", step="day", stepmode="backward"),
                    dict(count=90, label="90d", step="day", stepmode="backward"),
                    dict(step="all", label="All"),
                ])
            ),
        ),
    )

    return fig


def render_dao_vote_chart(proposals: list[dict]) -> go.Figure:
    """Render DAO vote distribution as horizontal bar chart.

    Args:
        proposals: List of proposal dicts with votes_for, votes_against, title

    Returns:
        Plotly Figure with vote bars
    """
    # Filter to active and recently resolved (last 5)
    recent = proposals[-5:] if len(proposals) > 5 else proposals
    if not recent:
        return go.Figure()

    # Prepare data
    titles = [p["title"][:30] + "..." if len(p["title"]) > 30 else p["title"] for p in recent]
    votes_for = [p["votes_for"] for p in recent]
    votes_against = [p["votes_against"] for p in recent]

    fig = go.Figure()

    # Green bars for votes_for
    fig.add_trace(go.Bar(
        y=titles,
        x=votes_for,
        name="For",
        orientation="h",
        marker=dict(color="#00ff88"),
    ))

    # Red bars for votes_against
    fig.add_trace(go.Bar(
        y=titles,
        x=votes_against,
        name="Against",
        orientation="h",
        marker=dict(color="#ff4444"),
    ))

    # Approval threshold line (60%)
    max_votes = max(max(votes_for, default=0), max(votes_against, default=0))
    threshold = max_votes * 0.6 if max_votes > 0 else 60
    fig.add_vline(
        x=threshold,
        line_dash="dash",
        line_color="#ffaa00",
        annotation_text="60% threshold",
    )

    # Layout
    fig.update_layout(
        template="plotly_dark",
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(10,10,15,0.8)",
        height=250,
        margin=dict(l=10, r=10, t=30, b=10),
        barmode="stack",
        legend=dict(orientation="h", y=1.1),
        xaxis_title="Votes",
    )

    return fig


def render_progress_bar(progress: dict) -> str:
    """Render simulation progress bar as HTML.

    Args:
        progress: Dict with current_step, total_steps, progress_pct, current_date, step_size

    Returns:
        HTML string with progress bar
    """
    current = progress.get("current_step", 0)
    total = progress.get("total_steps", 1)
    pct = progress.get("progress_pct", 0)
    date = progress.get("current_date", "N/A")
    step_size = progress.get("step_size", "daily")

    return f"""
    <div class="progress-container">
        <div class="progress-text">
            <span>Step {current}/{total} — {date} ({step_size})</span>
            <span>{pct:.1f}%</span>
        </div>
        <div class="progress-bar-track">
            <div class="progress-bar-fill" style="width: {pct}%;"></div>
        </div>
    </div>
    """


def render_veto_banner(veto_reason: str) -> str:
    """Render veto alert banner as HTML.

    Args:
        veto_reason: Reason for veto

    Returns:
        HTML string with pulsing red banner
    """
    return f"""
    <div class="veto-banner">
        🚨 VETO: {veto_reason}
    </div>
    """


def render_secondary_metrics(metrics: dict) -> str:
    """Render secondary metrics row as HTML.

    Args:
        metrics: Portfolio metrics dict with sortino, calmar_ratio, var_95, alpha, etc.

    Returns:
        HTML string with metric chips
    """
    sortino = metrics.get("sortino", 0)
    calmar = metrics.get("calmar_ratio", 0)
    var_95 = metrics.get("var_95", 0)
    alpha = metrics.get("alpha", 0)
    benchmark_pnl = metrics.get("benchmark_pnl_pct", 0)
    volatility = metrics.get("volatility_ann", 0)

    return f"""
    <div class="secondary-metrics">
        <div class="mini-metric">
            <div class="label">Sortino</div>
            <div>{sortino:.2f}</div>
        </div>
        <div class="mini-metric">
            <div class="label">Calmar</div>
            <div>{calmar:.2f}</div>
        </div>
        <div class="mini-metric">
            <div class="label">VaR 95%</div>
            <div>{var_95:.2f}%</div>
        </div>
        <div class="mini-metric">
            <div class="label">Alpha</div>
            <div>{alpha:.2f}%</div>
        </div>
        <div class="mini-metric">
            <div class="label">Benchmark PnL</div>
            <div>{benchmark_pnl:+.1f}%</div>
        </div>
        <div class="mini-metric">
            <div class="label">Volatility</div>
            <div>{volatility:.1f}%</div>
        </div>
    </div>
    """
