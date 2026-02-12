"""AutoHedge DAO — Multi-Agent Crypto Hedge Fund Simulator."""

import streamlit as st
import plotly.graph_objects as go
import plotly.express as px
import pandas as pd
import time
import json

from config import INITIAL_CAPITAL, CRYPTO_LABELS
from market.data_fetcher import fetch_historical_prices, get_market_snapshot
from market.simulator import MarketSimulator, PRESET_EVENTS
from portfolio.portfolio import Portfolio
from agents.swarm import AgentSwarm
from dao.governance import DAOGovernance
from dashboard.styles import MAIN_CSS, get_recommendation_badge, get_pnl_class

# --- Page Config ---
st.set_page_config(
    page_title="AutoHedge DAO",
    page_icon="🤖",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.markdown(MAIN_CSS, unsafe_allow_html=True)


# --- Session State Init ---
def init_state():
    if "initialized" not in st.session_state:
        st.session_state.initialized = False
        st.session_state.market_data = None
        st.session_state.simulator = MarketSimulator()
        st.session_state.portfolio = Portfolio()
        st.session_state.swarm = AgentSwarm()
        st.session_state.dao = DAOGovernance()
        st.session_state.running = False
        st.session_state.current_step = 0
        st.session_state.activity_feed = []
        st.session_state.round_results = []
        st.session_state.speed = 1.0


init_state()


# --- Header ---
st.markdown("""
<div class="main-header">
    <h1>🤖 AutoHedge DAO</h1>
    <p>Multi-Agent Crypto Hedge Fund with DAO Governance — Powered by Gemini AI</p>
</div>
""", unsafe_allow_html=True)


# --- Sidebar: Controls ---
with st.sidebar:
    st.markdown("## ⚙️ Control Panel")

    # Data loading
    st.markdown("### 📡 Market Data")
    if st.button("📥 Load Market Data", use_container_width=True, type="primary"):
        with st.spinner("Fetching historical crypto data..."):
            st.session_state.market_data = fetch_historical_prices()
            st.session_state.initialized = True
            st.session_state.activity_feed.insert(0, {
                "type": "event",
                "message": "📡 Market data loaded — BTC, ETH, SOL (90 days)",
                "time": time.strftime("%H:%M:%S"),
            })
        st.success("Data loaded!")
        st.rerun()

    if st.session_state.initialized:
        st.markdown("---")
        st.markdown("### 🎮 Simulation")

        col1, col2 = st.columns(2)
        with col1:
            run_btn = st.button("▶️ Run Round", use_container_width=True, type="primary")
        with col2:
            reset_btn = st.button("🔄 Reset", use_container_width=True)

        st.session_state.speed = st.slider("Speed (sec/round)", 0.5, 5.0, 1.0, 0.5)

        auto_run = st.toggle("🔁 Auto-run", value=False)
        auto_rounds = st.number_input("Auto-run rounds", 1, 20, 5)

        st.markdown("---")
        st.markdown("### 💥 Inject Event")

        event_options = {k: v.name for k, v in PRESET_EVENTS.items()}
        selected_event = st.selectbox(
            "Select event",
            options=list(event_options.keys()),
            format_func=lambda x: f"{event_options[x]}",
        )

        if st.button("⚡ Inject Event", use_container_width=True):
            event = PRESET_EVENTS[selected_event]
            st.session_state.simulator.inject_event(event)
            st.session_state.activity_feed.insert(0, {
                "type": "event",
                "message": f"⚡ EVENT: {event.name} — {event.description}",
                "time": time.strftime("%H:%M:%S"),
            })
            st.rerun()

        st.markdown("---")
        st.markdown("### 🏛️ DAO Governance")

        proposal_title = st.text_input("Proposal title", placeholder="e.g., Reduce risk limits")
        proposal_desc = st.text_area("Description", placeholder="Describe the proposal...", height=80)
        if st.button("📋 Submit Proposal", use_container_width=True):
            if proposal_title:
                st.session_state.dao.create_proposal(
                    title=proposal_title,
                    description=proposal_desc or "No description",
                    proposer="Class Participant",
                    action="custom",
                )
                st.session_state.activity_feed.insert(0, {
                    "type": "event",
                    "message": f"🏛️ New proposal: {proposal_title}",
                    "time": time.strftime("%H:%M:%S"),
                })
                st.rerun()

        st.markdown("---")
        st.markdown("### 📊 Parameters")
        st.session_state.dao.performance_threshold = st.slider(
            "DAO intervention threshold (%)", -30.0, -5.0, -10.0, 1.0
        )

    st.markdown("---")
    st.markdown(
        '<p style="color: #4a4a6a; font-size: 0.7rem; text-align: center;">'
        'AutoHedge DAO — UB Fintech Master 2026</p>',
        unsafe_allow_html=True,
    )


# --- Main Content ---
if not st.session_state.initialized:
    st.markdown("""
    <div style="text-align: center; padding: 4rem 2rem;">
        <h2 style="color: #00d4ff;">Welcome to AutoHedge DAO</h2>
        <p style="color: #8892b0; font-size: 1.2rem;">
            A multi-agent crypto hedge fund powered by AI with decentralized governance
        </p>
        <br>
        <p style="color: #c8d6e5;">
            👈 Click <b>Load Market Data</b> in the sidebar to begin
        </p>
        <br><br>
        <div style="display: flex; justify-content: center; gap: 2rem; flex-wrap: wrap;">
            <div class="metric-card" style="width: 180px;">
                <div style="font-size: 2rem;">🌍</div>
                <div class="label">Macro Analyst</div>
                <div style="color: #8892b0; font-size: 0.75rem;">Market trends & cycles</div>
            </div>
            <div class="metric-card" style="width: 180px;">
                <div style="font-size: 2rem;">📊</div>
                <div class="label">Quant Analyst</div>
                <div style="color: #8892b0; font-size: 0.75rem;">Technical signals</div>
            </div>
            <div class="metric-card" style="width: 180px;">
                <div style="font-size: 2rem;">🛡️</div>
                <div class="label">Risk Manager</div>
                <div style="color: #8892b0; font-size: 0.75rem;">Capital protection</div>
            </div>
            <div class="metric-card" style="width: 180px;">
                <div style="font-size: 2rem;">👔</div>
                <div class="label">Portfolio Manager</div>
                <div style="color: #8892b0; font-size: 0.75rem;">Final decisions</div>
            </div>
        </div>
    </div>
    """, unsafe_allow_html=True)
    st.stop()


# --- Run Round Logic ---
def run_single_round():
    sim = st.session_state.simulator
    step_result = sim.step()
    step = sim.current_step

    # Get market snapshot
    base_snapshot = get_market_snapshot(st.session_state.market_data, step)
    market = sim.get_modified_snapshot(base_snapshot)

    # Portfolio state for agents
    portfolio = st.session_state.portfolio
    metrics = portfolio.get_metrics()
    portfolio_state = {
        "total_value": metrics["total_value"],
        "pnl_pct": metrics["pnl_pct"],
        "cash": portfolio.cash,
        "sharpe": metrics["sharpe"],
        "max_drawdown": metrics["max_drawdown"],
    }

    # Events context
    extra = ""
    for ev in step_result["events"]:
        extra += f"MARKET EVENT: {ev.name} — {ev.description}. "
        st.session_state.activity_feed.insert(0, {
            "type": "event",
            "message": f"⚡ {ev.name}: {ev.description}",
            "time": time.strftime("%H:%M:%S"),
        })

    # Run agent swarm
    round_result = st.session_state.swarm.run_round(market, portfolio_state, extra_context=extra)

    # Execute trades
    for trade in round_result["trades"]:
        trade.step = step
        portfolio.execute_trade(trade, market)

    # Record portfolio snapshot
    portfolio.record_snapshot(market, step)

    # Add events to feed
    for ev in round_result["events"]:
        st.session_state.activity_feed.insert(0, {
            "type": ev["type"],
            "message": ev["message"],
            "time": time.strftime("%H:%M:%S"),
        })

    # Check DAO intervention
    current_pnl = metrics["pnl_pct"]
    if st.session_state.dao.check_intervention(current_pnl):
        st.session_state.activity_feed.insert(0, {
            "type": "veto",
            "message": f"🚨 DAO INTERVENTION TRIGGERED — PnL: {current_pnl:.1f}%",
            "time": time.strftime("%H:%M:%S"),
        })

    st.session_state.round_results.append(round_result)
    st.session_state.current_step = step


# Handle button clicks
if st.session_state.initialized:
    if run_btn:
        with st.spinner("🤖 Agents analyzing market..."):
            run_single_round()
        st.rerun()

    if reset_btn:
        st.session_state.simulator.reset()
        st.session_state.portfolio.reset()
        st.session_state.swarm.reset()
        st.session_state.dao.reset()
        st.session_state.activity_feed = []
        st.session_state.round_results = []
        st.session_state.current_step = 0
        st.rerun()

    if auto_run:
        for i in range(int(auto_rounds)):
            with st.spinner(f"🤖 Round {i + 1}/{int(auto_rounds)}..."):
                run_single_round()
            time.sleep(st.session_state.speed)
        st.rerun()


# --- Dashboard Layout ---
metrics = st.session_state.portfolio.get_metrics()

# Top metrics row
m1, m2, m3, m4, m5, m6 = st.columns(6)
with m1:
    pnl_class = get_pnl_class(metrics["pnl"])
    st.markdown(f"""
    <div class="metric-card">
        <div class="label">Portfolio Value</div>
        <div class="value">${metrics['total_value']:,.0f}</div>
    </div>""", unsafe_allow_html=True)
with m2:
    st.markdown(f"""
    <div class="metric-card">
        <div class="label">PnL</div>
        <div class="value {pnl_class}">{metrics['pnl_pct']:+.1f}%</div>
    </div>""", unsafe_allow_html=True)
with m3:
    sharpe_class = "positive" if metrics["sharpe"] > 1 else "neutral" if metrics["sharpe"] > 0 else "negative"
    st.markdown(f"""
    <div class="metric-card">
        <div class="label">Sharpe Ratio</div>
        <div class="value {sharpe_class}">{metrics['sharpe']:.2f}</div>
    </div>""", unsafe_allow_html=True)
with m4:
    dd_class = "positive" if metrics["max_drawdown"] < 5 else "negative" if metrics["max_drawdown"] > 15 else "neutral"
    st.markdown(f"""
    <div class="metric-card">
        <div class="label">Max Drawdown</div>
        <div class="value {dd_class}">{metrics['max_drawdown']:.1f}%</div>
    </div>""", unsafe_allow_html=True)
with m5:
    st.markdown(f"""
    <div class="metric-card">
        <div class="label">Total Trades</div>
        <div class="value">{metrics['total_trades']}</div>
    </div>""", unsafe_allow_html=True)
with m6:
    st.markdown(f"""
    <div class="metric-card">
        <div class="label">Round</div>
        <div class="value">{st.session_state.current_step}</div>
    </div>""", unsafe_allow_html=True)

st.markdown("<br>", unsafe_allow_html=True)

# Main content: 3 columns
col_agents, col_market, col_feed = st.columns([2, 2, 1.5])

# --- Column 1: Agent Hive ---
with col_agents:
    st.markdown("### 🐝 Agent Hive")

    agent_states = st.session_state.swarm.get_agent_states()

    # Consensus indicator
    if st.session_state.round_results:
        last_round = st.session_state.round_results[-1]
        consensus = last_round.get("consensus", {})
        direction = consensus.get("direction", "hold")
        level = consensus.get("level", "Waiting...")
        strength = consensus.get("strength", 0)

        consensus_color = "#00ff88" if "BUY" in level.upper() else "#ff4444" if "SELL" in level.upper() else "#ffaa00"
        st.markdown(f"""
        <div class="consensus-box" style="border-color: {consensus_color};">
            <div style="font-size: 0.75rem; color: #8892b0; text-transform: uppercase;">Consensus</div>
            <div style="font-size: 1.3rem; font-weight: bold; color: {consensus_color};">{level}</div>
            <div style="font-size: 0.8rem; color: #8892b0;">Strength: {strength:.0%}</div>
        </div>
        """, unsafe_allow_html=True)

    # Agent cards
    for agent in agent_states:
        rec = agent["recommendation"]
        badge = get_recommendation_badge(rec)
        confidence = agent["confidence"]
        conf_color = "#00ff88" if confidence > 0.7 else "#ffaa00" if confidence > 0.4 else "#ff4444"

        thinking = agent["thinking"]
        if len(thinking) > 300:
            thinking = thinking[:300] + "..."

        st.markdown(f"""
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
        """, unsafe_allow_html=True)


# --- Column 2: Market & Portfolio Charts ---
with col_market:
    st.markdown("### 📈 Market & Portfolio")

    tab_market, tab_portfolio, tab_allocation = st.tabs(["Market", "Portfolio", "Allocation"])

    with tab_market:
        if st.session_state.market_data:
            # Price chart
            fig = go.Figure()
            step = st.session_state.current_step or len(
                list(st.session_state.market_data.values())[0]
            )

            for symbol, df in st.session_state.market_data.items():
                display_df = df.iloc[:step] if step < len(df) else df
                modifier = st.session_state.simulator.price_modifiers.get(symbol, 1.0)

                fig.add_trace(go.Scatter(
                    x=display_df["date"],
                    y=display_df["price"] * modifier,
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
            st.plotly_chart(fig, use_container_width=True)

    with tab_portfolio:
        if st.session_state.portfolio.history:
            history = st.session_state.portfolio.history
            fig = go.Figure()

            fig.add_trace(go.Scatter(
                x=list(range(len(history))),
                y=[h["total_value"] for h in history],
                name="Portfolio Value",
                fill="tozeroy",
                fillcolor="rgba(0, 212, 255, 0.1)",
                line=dict(color="#00d4ff", width=2),
            ))

            # Add initial capital line
            fig.add_hline(
                y=INITIAL_CAPITAL,
                line_dash="dash",
                line_color="#ffaa00",
                annotation_text="Initial Capital",
            )

            fig.update_layout(
                template="plotly_dark",
                paper_bgcolor="rgba(0,0,0,0)",
                plot_bgcolor="rgba(10,10,15,0.8)",
                height=350,
                margin=dict(l=10, r=10, t=30, b=10),
                yaxis_title="Value (USD)",
                xaxis_title="Round",
            )
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.info("Run a round to see portfolio performance")

    with tab_allocation:
        if st.session_state.market_data and st.session_state.current_step > 0:
            base = get_market_snapshot(
                st.session_state.market_data, st.session_state.current_step
            )
            market = st.session_state.simulator.get_modified_snapshot(base)
            alloc = st.session_state.portfolio.get_allocation(market)

            labels = list(alloc.keys())
            values = list(alloc.values())
            colors = ["#f7931a", "#627eea", "#00ffa3", "#00d4ff"][:len(labels)]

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
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.info("Run a round to see allocation")


# --- Column 3: Activity Feed + DAO ---
with col_feed:
    st.markdown("### 📡 Live Feed")

    feed_tab, dao_tab, trades_tab = st.tabs(["Activity", "DAO", "Trades"])

    with feed_tab:
        if st.session_state.activity_feed:
            feed_html = '<div class="scroll-container">'
            for item in st.session_state.activity_feed[:30]:
                css_class = item.get("type", "analysis")
                feed_html += f"""
                <div class="feed-item {css_class}">
                    <span style="color: #4a4a6a; font-size: 0.7rem;">{item.get('time', '')}</span><br>
                    {item['message']}
                </div>
                """
            feed_html += "</div>"
            st.markdown(feed_html, unsafe_allow_html=True)
        else:
            st.markdown(
                '<p style="color: #4a4a6a; text-align: center; padding: 2rem;">'
                'No activity yet — run a round to see agents in action</p>',
                unsafe_allow_html=True,
            )

    with dao_tab:
        st.markdown('<div class="dao-panel">', unsafe_allow_html=True)

        proposals = st.session_state.dao.get_all_proposals()
        if proposals:
            for p in proposals:
                status_color = (
                    "#00ff88" if p["status"] == "passed"
                    else "#ff4444" if p["status"] == "rejected"
                    else "#ffaa00"
                )
                st.markdown(f"""
                <div class="proposal-card">
                    <div style="display: flex; justify-content: space-between;">
                        <b style="color: #00d4ff;">#{p['id']}: {p['title']}</b>
                        <span style="color: {status_color}; font-weight: bold;">{p['status'].upper()}</span>
                    </div>
                    <p style="color: #8892b0; font-size: 0.8rem; margin: 0.3rem 0;">{p['description']}</p>
                    <div style="font-size: 0.8rem;">
                        ✅ For: {p['votes_for']} | ❌ Against: {p['votes_against']} | Approval: {p['approval_pct']}%
                    </div>
                </div>
                """, unsafe_allow_html=True)

                if p["status"] == "active":
                    vcol1, vcol2 = st.columns(2)
                    with vcol1:
                        if st.button(f"👍 Vote Yes #{p['id']}", key=f"yes_{p['id']}"):
                            st.session_state.dao.vote(p["id"], True, token_weight=50)
                            st.rerun()
                    with vcol2:
                        if st.button(f"👎 Vote No #{p['id']}", key=f"no_{p['id']}"):
                            st.session_state.dao.vote(p["id"], False, token_weight=50)
                            st.rerun()
        else:
            st.markdown(
                '<p style="color: #4a4a6a; text-align: center;">No proposals yet</p>',
                unsafe_allow_html=True,
            )
        st.markdown("</div>", unsafe_allow_html=True)

    with trades_tab:
        trades = st.session_state.portfolio.trades
        if trades:
            for trade in reversed(trades[-15:]):
                color = "#00ff88" if trade.action == "buy" else "#ff4444"
                veto_tag = ' <span class="badge badge-veto">VETOED</span>' if trade.vetoed else ""
                st.markdown(f"""
                <div class="feed-item">
                    <span style="color: {color}; font-weight: bold;">{trade.action.upper()}</span>
                    {trade.symbol} — ${trade.amount_usd:,.0f} @ ${trade.price:,.2f}
                    {veto_tag}
                    <br><span style="color: #4a4a6a; font-size: 0.75rem;">
                    Round {trade.step} | {trade.reasoning[:80]}</span>
                </div>
                """, unsafe_allow_html=True)
        else:
            st.markdown(
                '<p style="color: #4a4a6a; text-align: center;">No trades yet</p>',
                unsafe_allow_html=True,
            )
