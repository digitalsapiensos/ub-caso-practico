"""Dark theme CSS styling for the dashboard."""

MAIN_CSS = """
<style>
    /* Main dark theme */
    .stApp {
        background-color: #0a0a0f;
        color: #e0e0e0;
    }

    /* Header styling */
    .main-header {
        background: linear-gradient(135deg, #1a1a2e 0%, #16213e 50%, #0f3460 100%);
        padding: 1.5rem 2rem;
        border-radius: 12px;
        margin-bottom: 1.5rem;
        border: 1px solid #1e3a5f;
        text-align: center;
    }

    .main-header h1 {
        color: #00d4ff;
        font-size: 2rem;
        margin: 0;
        text-shadow: 0 0 20px rgba(0, 212, 255, 0.3);
    }

    .main-header p {
        color: #8892b0;
        margin: 0.3rem 0 0 0;
    }

    /* Metric cards */
    .metric-card {
        background: linear-gradient(145deg, #1a1a2e, #16213e);
        border: 1px solid #1e3a5f;
        border-radius: 10px;
        padding: 1rem 1.2rem;
        text-align: center;
    }

    .metric-card .value {
        font-size: 1.6rem;
        font-weight: bold;
        color: #00d4ff;
    }

    .metric-card .label {
        font-size: 0.8rem;
        color: #8892b0;
        text-transform: uppercase;
        letter-spacing: 1px;
    }

    .positive { color: #00ff88 !important; }
    .negative { color: #ff4444 !important; }
    .neutral { color: #ffaa00 !important; }

    /* Secondary metrics row */
    .secondary-metrics {
        display: flex;
        justify-content: center;
        gap: 1rem;
        margin-bottom: 1rem;
    }

    .secondary-metrics .mini-metric {
        text-align: center;
        padding: 0.3rem 0.8rem;
        background: rgba(26, 26, 46, 0.6);
        border-radius: 6px;
        font-size: 0.8rem;
    }

    .secondary-metrics .mini-metric .label {
        color: #8892b0;
        font-size: 0.65rem;
        text-transform: uppercase;
    }

    /* Agent cards */
    .agent-card {
        background: linear-gradient(145deg, #1a1a2e, #0d1b2a);
        border: 1px solid #1e3a5f;
        border-radius: 10px;
        padding: 1rem;
        margin-bottom: 0.8rem;
        transition: all 0.3s ease;
    }

    .agent-card:hover {
        border-color: #00d4ff;
        box-shadow: 0 0 15px rgba(0, 212, 255, 0.1);
    }

    .agent-card .agent-name {
        font-size: 1rem;
        font-weight: bold;
        color: #00d4ff;
    }

    .agent-card .agent-role {
        font-size: 0.75rem;
        color: #8892b0;
    }

    .agent-card .agent-thinking {
        font-size: 0.85rem;
        color: #c8d6e5;
        margin-top: 0.5rem;
        padding: 0.5rem;
        background: rgba(0, 0, 0, 0.3);
        border-radius: 6px;
        border-left: 3px solid #00d4ff;
    }

    /* Recommendation badges */
    .badge {
        display: inline-block;
        padding: 0.2rem 0.6rem;
        border-radius: 12px;
        font-size: 0.75rem;
        font-weight: bold;
        text-transform: uppercase;
    }

    .badge-buy { background: rgba(0, 255, 136, 0.2); color: #00ff88; border: 1px solid #00ff88; }
    .badge-sell { background: rgba(255, 68, 68, 0.2); color: #ff4444; border: 1px solid #ff4444; }
    .badge-hold { background: rgba(255, 170, 0, 0.2); color: #ffaa00; border: 1px solid #ffaa00; }
    .badge-veto { background: rgba(255, 0, 0, 0.3); color: #ff0000; border: 1px solid #ff0000; }

    /* Activity feed */
    .feed-item {
        padding: 0.6rem 0.8rem;
        margin-bottom: 0.4rem;
        background: rgba(26, 26, 46, 0.6);
        border-radius: 6px;
        border-left: 3px solid #1e3a5f;
        font-size: 0.85rem;
    }

    .feed-item.veto { border-left-color: #ff4444; }
    .feed-item.decision { border-left-color: #00ff88; }
    .feed-item.analysis { border-left-color: #00d4ff; }
    .feed-item.event { border-left-color: #ffaa00; }

    /* DAO panel */
    .dao-panel {
        background: linear-gradient(145deg, #1a0a2e, #0d1b2a);
        border: 1px solid #4a1a6b;
        border-radius: 10px;
        padding: 1rem;
    }

    .proposal-card {
        background: rgba(0, 0, 0, 0.3);
        border: 1px solid #2a2a4a;
        border-radius: 8px;
        padding: 0.8rem;
        margin-bottom: 0.5rem;
    }

    /* Consensus indicator */
    .consensus-box {
        background: linear-gradient(145deg, #0a2a1a, #0d1b2a);
        border: 2px solid #00ff88;
        border-radius: 10px;
        padding: 1rem;
        text-align: center;
        margin: 0.5rem 0;
    }

    .consensus-box.split {
        border-color: #ffaa00;
    }

    /* Hive visualization */
    .hive-container {
        display: flex;
        justify-content: center;
        gap: 1rem;
        flex-wrap: wrap;
        padding: 1rem;
    }

    .hive-node {
        width: 120px;
        height: 120px;
        border-radius: 50%;
        display: flex;
        flex-direction: column;
        align-items: center;
        justify-content: center;
        border: 2px solid;
        font-size: 0.75rem;
        text-align: center;
        transition: all 0.5s ease;
    }

    /* Scrollable containers */
    .scroll-container {
        max-height: 400px;
        overflow-y: auto;
        padding-right: 0.5rem;
    }

    /* Event banner */
    .event-banner {
        background: linear-gradient(135deg, #2a1a0a, #1a0a0a);
        border: 1px solid #ff6600;
        border-radius: 8px;
        padding: 0.8rem;
        margin-bottom: 1rem;
        text-align: center;
        animation: pulse 2s infinite;
    }

    @keyframes pulse {
        0%, 100% { opacity: 1; }
        50% { opacity: 0.7; }
    }

    /* Hide Streamlit defaults */
    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}
    header {visibility: hidden;}

    /* Hive graph container */
    .hive-graph {
        background: linear-gradient(145deg, #0a0a1a, #0d1b2a);
        border: 1px solid #1e3a5f;
        border-radius: 10px;
        padding: 0.5rem;
    }

    /* Progress bar */
    .progress-container {
        background: rgba(26, 26, 46, 0.6);
        border-radius: 8px;
        padding: 0.5rem 1rem;
        margin-bottom: 1rem;
    }

    .progress-bar-track {
        background: #1a1a2e;
        border-radius: 4px;
        height: 8px;
        overflow: hidden;
        margin-top: 0.3rem;
    }

    .progress-bar-fill {
        height: 100%;
        border-radius: 4px;
        background: linear-gradient(90deg, #00d4ff, #00ff88);
        transition: width 0.5s ease;
    }

    .progress-text {
        font-size: 0.75rem;
        color: #8892b0;
        display: flex;
        justify-content: space-between;
    }

    /* Veto banner (override event-banner for veto) */
    .veto-banner {
        background: linear-gradient(135deg, #2a0a0a, #1a0a0a);
        border: 2px solid #ff4444;
        border-radius: 8px;
        padding: 0.8rem;
        margin-bottom: 1rem;
        text-align: center;
        animation: pulse 2s infinite;
        color: #ff4444;
        font-weight: bold;
    }

    /* Agent allocation mini-bars in agent cards */
    .agent-allocations {
        display: flex;
        gap: 4px;
        margin-top: 0.3rem;
        flex-wrap: wrap;
    }

    .alloc-chip {
        font-size: 0.65rem;
        padding: 1px 6px;
        border-radius: 4px;
        background: rgba(0, 212, 255, 0.15);
        color: #00d4ff;
    }
</style>
"""


def get_recommendation_badge(rec: str) -> str:
    rec = rec.lower().replace("_", " ")
    if "buy" in rec:
        return f'<span class="badge badge-buy">{rec}</span>'
    if "sell" in rec:
        return f'<span class="badge badge-sell">{rec}</span>'
    if "veto" in rec:
        return f'<span class="badge badge-veto">VETOED</span>'
    return f'<span class="badge badge-hold">{rec}</span>'


def get_pnl_class(value: float) -> str:
    if value > 0:
        return "positive"
    if value < 0:
        return "negative"
    return "neutral"
