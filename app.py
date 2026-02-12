"""AutoHedge DAO — Multi-Agent Crypto Hedge Fund Simulator."""

import streamlit as st
import plotly.graph_objects as go
import time

from config import INITIAL_CAPITAL
from market.data_fetcher import fetch_historical_prices
from market.simulator import MarketSimulator
from portfolio.portfolio import Portfolio
from agents.swarm import AgentSwarm
from dao.governance import DAOGovernance
from dashboard.styles import MAIN_CSS, get_recommendation_badge, get_pnl_class
from dashboard.components import (
    render_metric_card,
    render_agent_card,
    render_consensus_box,
    render_portfolio_chart,
    render_market_chart,
    render_allocation_chart,
    render_activity_feed,
    render_hive_visualization,
    render_market_chart_with_indicators,
    render_dao_vote_chart,
    render_progress_bar,
    render_veto_banner,
    render_secondary_metrics,
)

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
        st.session_state.simulator = None  # Created after data load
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
            market_data = fetch_historical_prices()
            st.session_state.market_data = market_data

            # Initialize simulator with market data
            sim = MarketSimulator()
            sim.initialize(market_data)
            st.session_state.simulator = sim

            # Initialize BTC benchmark
            btc_df = market_data["BTC"]
            btc_initial_price = btc_df.iloc[0]["close"]
            st.session_state.portfolio.initialize_benchmark(btc_initial_price)

            st.session_state.initialized = True
            st.session_state.activity_feed.insert(0, {
                "type": "event",
                "message": "📡 Market data loaded — BTC, ETH, SOL, BNB, XRP (90 days)",
                "time": time.strftime("%H:%M:%S"),
            })
        st.success("Data loaded!")
        st.rerun()

    run_btn = False
    reset_btn = False
    auto_run = False
    auto_rounds = 5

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
    portfolio = st.session_state.portfolio

    # Step simulator forward
    step_result = sim.step()
    step = step_result["step"]
    snapshot = step_result["snapshot"]  # This IS the market snapshot now

    # Portfolio state for agents
    metrics = portfolio.get_metrics()
    portfolio_state = {
        "total_value": metrics["total_value"],
        "pnl_pct": metrics["pnl_pct"],
        "cash": portfolio.cash,
        "sharpe": metrics["sharpe"],
        "max_drawdown": metrics["max_drawdown"],
    }

    # Run agent swarm
    round_result = st.session_state.swarm.run_round(snapshot, portfolio_state)

    # Execute allocation (Phase 2 API — NOT individual trades)
    allocations = round_result["allocations"]
    trades = portfolio.execute_allocation(
        allocations=allocations,
        current_prices=snapshot,
        step=step,
        agent="PortfolioManager",
        reasoning=round_result.get("phase_3_decision", {}).get("thinking", "Swarm consensus"),
    )

    # Record portfolio snapshot + benchmark
    portfolio.record_snapshot(snapshot, step)

    # Store round result with actual trades for display
    round_result["trades"] = trades

    # Add events to feed
    for ev in round_result.get("events", []):
        st.session_state.activity_feed.insert(0, {
            "type": ev.get("type", "analysis"),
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
        if st.session_state.simulator:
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
    html = render_metric_card("Portfolio Value", f"${metrics['total_value']:,.0f}")
    st.markdown(html, unsafe_allow_html=True)
with m2:
    html = render_metric_card("PnL", f"{metrics['pnl_pct']:+.1f}%", pnl_class)
    st.markdown(html, unsafe_allow_html=True)
with m3:
    sharpe_class = "positive" if metrics["sharpe"] > 1 else "neutral" if metrics["sharpe"] > 0 else "negative"
    html = render_metric_card("Sharpe Ratio", f"{metrics['sharpe']:.2f}", sharpe_class)
    st.markdown(html, unsafe_allow_html=True)
with m4:
    dd_class = "positive" if metrics["max_drawdown"] < 5 else "negative" if metrics["max_drawdown"] > 15 else "neutral"
    html = render_metric_card("Max Drawdown", f"{metrics['max_drawdown']:.1f}%", dd_class)
    st.markdown(html, unsafe_allow_html=True)
with m5:
    html = render_metric_card("Total Trades", str(metrics['total_trades']))
    st.markdown(html, unsafe_allow_html=True)
with m6:
    html = render_metric_card("Round", str(st.session_state.current_step))
    st.markdown(html, unsafe_allow_html=True)

# Secondary metrics row (using new component)
if st.session_state.portfolio.history:
    st.markdown(render_secondary_metrics(metrics), unsafe_allow_html=True)

# Progress bar
if st.session_state.simulator:
    progress = st.session_state.simulator.get_progress()
    if progress["total_steps"] > 0:
        st.markdown(render_progress_bar(progress), unsafe_allow_html=True)

st.markdown("<br>", unsafe_allow_html=True)

# Main content: 3 columns
col_agents, col_market, col_feed = st.columns([2, 2, 1.5])

# --- Column 1: Agent Hive ---
with col_agents:
    st.markdown("### 🐝 Agent Hive")

    agent_states = st.session_state.swarm.get_agent_states()

    # Hive node graph
    consensus = None
    if st.session_state.round_results:
        last_round = st.session_state.round_results[-1]
        consensus = last_round.get("consensus")

    hive_fig = render_hive_visualization(agent_states, consensus)
    st.plotly_chart(hive_fig, use_container_width=True, key="hive_graph")

    # Veto banner (if last round was vetoed)
    if st.session_state.round_results:
        last = st.session_state.round_results[-1]
        if last.get("vetoed"):
            st.markdown(render_veto_banner(last.get("veto_reason", "Risk limit exceeded")), unsafe_allow_html=True)

    # Consensus indicator
    if st.session_state.round_results:
        last_round = st.session_state.round_results[-1]
        consensus_data = last_round.get("consensus", {})
        html = render_consensus_box(consensus_data)
        st.markdown(html, unsafe_allow_html=True)

    # Agent cards with allocations
    for agent in agent_states:
        html = render_agent_card(agent, get_recommendation_badge)
        st.markdown(html, unsafe_allow_html=True)

        # Show allocation chips if present
        alloc = agent.get("allocations", {})
        if alloc:
            chips_html = '<div class="agent-allocations">'
            for sym, pct in alloc.items():
                if pct > 0:
                    chips_html += f'<span class="alloc-chip">{sym}: {pct:.0f}%</span>'
            chips_html += '</div>'
            st.markdown(chips_html, unsafe_allow_html=True)


# --- Column 2: Market & Portfolio Charts ---
with col_market:
    st.markdown("### 📈 Market & Portfolio")

    tab_market, tab_portfolio, tab_allocation = st.tabs(["Market", "Portfolio", "Allocation"])

    with tab_market:
        if st.session_state.market_data:
            # Asset selector for detailed view
            asset_options = list(st.session_state.market_data.keys())
            selected_asset = st.selectbox("Asset", asset_options, key="market_asset_select")

            # Multi-asset overview
            overview_fig = render_market_chart(st.session_state.market_data, st.session_state.current_step)
            st.plotly_chart(overview_fig, use_container_width=True)

            # Single-asset detail with indicators
            st.caption(f"{selected_asset} with SMA indicators")
            detail_fig = render_market_chart_with_indicators(
                st.session_state.market_data, st.session_state.current_step, selected_asset
            )
            st.plotly_chart(detail_fig, use_container_width=True)

    with tab_portfolio:
        if st.session_state.portfolio.history:
            fig = render_portfolio_chart(
                st.session_state.portfolio.history,
                INITIAL_CAPITAL,
                st.session_state.portfolio.benchmark_history
            )
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.info("Run a round to see portfolio performance")

    with tab_allocation:
        if st.session_state.market_data and st.session_state.current_step > 0:
            snapshot = st.session_state.simulator.get_current_snapshot()
            alloc = st.session_state.portfolio.get_allocation(snapshot)
            fig = render_allocation_chart(alloc)
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.info("Run a round to see allocation")


# --- Column 3: Activity Feed + DAO ---
with col_feed:
    st.markdown("### 📡 Live Feed")

    feed_tab, dao_tab, trades_tab = st.tabs(["Activity", "DAO", "Trades"])

    with feed_tab:
        html = render_activity_feed(st.session_state.activity_feed)
        st.markdown(html, unsafe_allow_html=True)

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
                st.markdown(
                    f'<b style="color: #00d4ff;">#{p["id"]}: {p["title"]}</b>'
                    f' <span style="color: {status_color}; font-weight: bold;">{p["status"].upper()}</span>',
                    unsafe_allow_html=True,
                )
                st.caption(p["description"])
                st.markdown(
                    f'For: {p["votes_for"]} | Against: {p["votes_against"]} | Approval: {p["approval_pct"]}%'
                )

                if p["status"] == "active":
                    vcol1, vcol2 = st.columns(2)
                    with vcol1:
                        if st.button(f"Vote Yes #{p['id']}", key=f"yes_{p['id']}"):
                            st.session_state.dao.vote(p["id"], True, token_weight=50)
                            st.rerun()
                    with vcol2:
                        if st.button(f"Vote No #{p['id']}", key=f"no_{p['id']}"):
                            st.session_state.dao.vote(p["id"], False, token_weight=50)
                            st.rerun()
                st.divider()

            # Vote distribution chart
            vote_fig = render_dao_vote_chart(proposals)
            st.plotly_chart(vote_fig, use_container_width=True)
        else:
            st.markdown(
                '<p style="color: #4a4a6a; text-align: center;">No proposals yet</p>',
                unsafe_allow_html=True,
            )
        st.markdown('</div>', unsafe_allow_html=True)

    with trades_tab:
        trades = st.session_state.portfolio.trades
        if trades:
            for trade in reversed(trades[-15:]):
                color = "#00ff88" if trade.action == "buy" else "#ff4444"
                veto_tag = " **VETOED**" if trade.vetoed else ""
                action_label = trade.action.upper()
                st.markdown(
                    f'<span style="color: {color}; font-weight: bold;">{action_label}</span>'
                    f' {trade.symbol} &mdash; ${trade.amount_usd:,.0f} @ ${trade.price:,.2f}{veto_tag}',
                    unsafe_allow_html=True,
                )
                st.caption(f"Round {trade.step} | {trade.reasoning[:80]}")
        else:
            st.markdown(
                '<p style="color: #4a4a6a; text-align: center;">No trades yet</p>',
                unsafe_allow_html=True,
            )
