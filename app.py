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
st.set_page_config(page_title="QuantDev: Mean-Reversion Monitor", layout="wide")

st.title("📈 QuantDev: Mean-Reversion Monitor")
st.caption("Live statistical arbitrage analytics for pairs trading (Binance Futures)")

# -----------------------------
# Sidebar Control Panel
# -----------------------------
st.sidebar.header("User Controls")
symbols = st.sidebar.multiselect(
    "Symbol Selection (X & Y)",
    ["BTCUSDT", "ETHUSDT", "SOLUSDT", "BNBUSDT", "ADAUSDT"],
    default=["BTCUSDT", "ETHUSDT"],
)

timeframe = st.sidebar.selectbox("Timeframe", ["1s", "1m", "5m"], index=0)
window = st.sidebar.slider("Rolling Window Size", 20, 200, 50)
run = st.sidebar.toggle("Start Live Feed", False)

# -----------------------------
# Session State & Ingestion
# -----------------------------
if "ingestor" not in st.session_state:
    st.session_state.ingestor = None

def start_async_loop(loop):
    asyncio.set_event_loop(loop)
    loop.run_forever()

if run and st.session_state.ingestor is None:
    if len(symbols) != 2:
        st.sidebar.error("Select exactly two symbols.")
    else:
        ingestor = BinanceFuturesIngestor(symbols)
        loop = asyncio.new_event_loop()
        thread = threading.Thread(target=start_async_loop, args=(loop,), daemon=True)
        thread.start()
        loop.call_soon_threadsafe(asyncio.create_task, ingestor.start())
        st.session_state.ingestor = ingestor
        st.sidebar.success("WebSocket Active")

if not run:
    st.info("Toggle 'Start Live Feed' to begin data collection.")
    st.session_state.ingestor = None
    st.stop()

# -----------------------------
# MAIN DISPLAY LOOP
# -----------------------------
dashboard = st.empty()

while True:
    ticks = st.session_state.ingestor.get_buffer()
    
    with dashboard.container():
        if len(ticks) < 10:
            st.info(f"Initializing... (Ticks received: {len(ticks)})")
        else:
            # 1. Pipeline: Resample -> Align
            bars = resample_ticks(ticks, timeframe)
            pair_data = align_pair(bars, symbols[0], symbols[1])

            # Sidebar Stats
            st.sidebar.divider()
            st.sidebar.write(f"**Buffer:** {len(ticks)} ticks")
            st.sidebar.write(f"**Aligned Rows:** {len(pair_data)}")

            if len(pair_data) < window:
                st.warning(f"Gathering data history: {len(pair_data)} / {window} rows")
            else:
                # 2. Quantitative Analytics
                hedge = rolling_hedge_ratio(pair_data, window)
                spread = compute_spread(pair_data, hedge)
                z = zscore(spread, window)
                corr = rolling_correlation(pair_data, window)

                # 3. Real-time Metrics
                m1, m2, m3 = st.columns(3)
                curr_z = z.iloc[-1]
                m1.metric("Rolling Hedge Ratio", f"{hedge.iloc[-1]:.4f}")
                m2.metric("Z-Score", f"{curr_z:.2f}")
                m3.metric("Corr (Rolling)", f"{corr.iloc[-1]:.2f}")

                # 4. Data Export Button (Added to Sidebar)
                # We combine everything into one dataframe for the CSV export
                export_df = pair_data.copy()
                export_df['hedge_ratio'] = hedge
                export_df['spread'] = spread
                export_df['z_score'] = z
                
                st.sidebar.download_button(
                    label="📥 Download Analytics CSV",
                    data=export_df.to_csv().encode('utf-8'),
                    file_name=f'analytics_{symbols[0]}_{symbols[1]}.csv',
                    mime='text/csv',
                )

                # 5. Visualizations
                st.subheader("Normalized Price Convergence")
                st.line_chart(pair_data / pair_data.iloc[0])

                col_l, col_r = st.columns(2)
                with col_l:
                    st.subheader("Spread Value")
                    st.line_chart(spread)
                with col_r:
                    st.subheader("Z-Score (Signals)")
                    st.line_chart(z)
                    
                    # Alerting Logic
                    if curr_z > 2.0:
                        st.error("🚨 ALERT: Z-Score > 2.0 (Short Spread)")
                    elif curr_z < -2.0:
                        st.success("🚨 ALERT: Z-Score < -2.0 (Long Spread)")

                # 6. Advanced Extension: Analytics Table (Brownie Points)
                with st.expander("View Latest Processed Data"):
                    st.table(export_df.tail(5))

    time.sleep(1)
    st.rerun()