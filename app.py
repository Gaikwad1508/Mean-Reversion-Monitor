import asyncio
import threading
import time
import pandas as pd
import streamlit as st

from ingestion.binance_ws import BinanceFuturesIngestor
from analytics_core.resample import resample_ticks
from analytics_core.pair_utils import align_pair
from analytics_core.hedge_ratio import rolling_hedge_ratio
from analytics_core.spread import compute_spread, zscore
from analytics_core.stats import rolling_correlation

# -----------------------------
# Streamlit Config
# -----------------------------
st.set_page_config(page_title="Live Mean-Reversion Monitor", layout="wide")
st.title("📈 Live Mean-Reversion Monitor")

# -----------------------------
# Sidebar Configuration
# -----------------------------
st.sidebar.header("Settings")
symbols = st.sidebar.multiselect(
    "Pair Selection",
    ["BTCUSDT", "ETHUSDT", "SOLUSDT", "BNBUSDT"],
    default=["BTCUSDT", "ETHUSDT"]
)

timeframe = st.sidebar.selectbox("Timeframe", ["1s", "1m", "5m"], index=0)
window = st.sidebar.slider("Rolling Window Size", 10, 200, 50)
run = st.sidebar.toggle("Start Live Feed", False)

# -----------------------------
# State & Ingestion Management
# -----------------------------
if "ingestor" not in st.session_state:
    st.session_state.ingestor = None

def start_async_loop(loop):
    asyncio.set_event_loop(loop)
    loop.run_forever()

if run and st.session_state.ingestor is None:
    if len(symbols) == 2:
        ingestor = BinanceFuturesIngestor(symbols)
        loop = asyncio.new_event_loop()
        thread = threading.Thread(target=start_async_loop, args=(loop,), daemon=True)
        thread.start()
        loop.call_soon_threadsafe(asyncio.create_task, ingestor.start())
        st.session_state.ingestor = ingestor
        st.success("WebSocket Started")
    else:
        st.error("Select exactly 2 symbols.")

if not run:
    st.session_state.ingestor = None
    st.stop()

# -----------------------------
# LIVE DASHBOARD
# -----------------------------
dashboard = st.empty()

while True:
    ticks = st.session_state.ingestor.get_buffer()
    
    with dashboard.container():
        # Display debug info
        st.sidebar.write(f"**Buffer Size:** {len(ticks)}")
        
        if len(ticks) < 10:
            st.info("Waiting for initial data...")
        else:
            # 1. Resample
            bars = resample_ticks(ticks, timeframe)
            
            # 2. Align
            pair_data = align_pair(bars, symbols[0], symbols[1])
            st.sidebar.write(f"**Aligned Rows:** {len(pair_data)}")

            # Check if we have enough data for the rolling window
            if len(pair_data) < window:
                st.warning(f"Building History: {len(pair_data)} / {window} aligned rows...")
            else:
                try:
                    # 3. Analytics
                    hedge = rolling_hedge_ratio(pair_data, window)
                    spread = compute_spread(pair_data, hedge)
                    z = zscore(spread, window)
                    corr = rolling_correlation(pair_data, window)

                    # 4. Metrics
                    m1, m2, m3 = st.columns(3)
                    m1.metric("Hedge Ratio", f"{hedge.iloc[-1]:.4f}")
                    m2.metric("Z-Score", f"{z.iloc[-1]:.2f}")
                    m3.metric("Correlation", f"{corr.iloc[-1]:.2f}")

                    # 5. Charts
                    st.subheader("Price Convergence (Normalized)")
                    st.line_chart(pair_data / pair_data.iloc[0])

                    col1, col2 = st.columns(2)
                    with col1:
                        st.subheader("Spread")
                        st.line_chart(spread)
                    with col2:
                        st.subheader("Z-Score")
                        st.line_chart(z)
                        
                except Exception as e:
                    st.error(f"Calculation Error: {e}")

    time.sleep(1)
    st.rerun()