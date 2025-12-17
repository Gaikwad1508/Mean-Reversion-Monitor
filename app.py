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
from analytics_core.stats import rolling_correlation, half_life


# -----------------------------
# Streamlit Config (MUST BE FIRST)
# -----------------------------
st.set_page_config(page_title="Live Mean-Reversion Monitor", layout="wide")

st.title("📈 Live Mean-Reversion Monitor")
st.caption("Real-time futures pair analytics (research prototype)")


# -----------------------------
# Sidebar
# -----------------------------
symbols = st.sidebar.multiselect(
    "Symbols",
    ["BTCUSDT", "ETHUSDT"],
    default=["BTCUSDT", "ETHUSDT"],
)

timeframe = st.sidebar.selectbox("Timeframe", ["1s", "1m", "5m"])
window = st.sidebar.slider("Rolling Window", 20, 120, 20)
run = st.sidebar.toggle("Run Live Feed", False)


# -----------------------------
# Session State
# -----------------------------
if "ingestor" not in st.session_state:
    st.session_state.ingestor = None
    st.session_state.loop = None
    st.session_state.thread = None


# -----------------------------
# Async loop runner
# -----------------------------
def start_async_loop(loop):
    asyncio.set_event_loop(loop)
    loop.run_forever()


# -----------------------------
# Start ingestion ONCE
# -----------------------------
if run and st.session_state.ingestor is None:
    ingestor = BinanceFuturesIngestor(symbols)

    loop = asyncio.new_event_loop()
    thread = threading.Thread(
        target=start_async_loop,
        args=(loop,),
        daemon=True,
    )
    thread.start()

    loop.call_soon_threadsafe(
        asyncio.create_task, ingestor.start()
    )

    st.session_state.ingestor = ingestor
    st.session_state.loop = loop
    st.session_state.thread = thread

    st.success("Live ingestion started")


if not run:
    st.info("Enable 'Run Live Feed' to start")
    st.stop()


# -----------------------------
# MAIN DISPLAY LOOP
# -----------------------------
ticks = st.session_state.ingestor.get_buffer()

st.sidebar.markdown("### Debug")
st.sidebar.write("Ticks:", len(ticks))

if len(ticks) < 20:
    st.info("Waiting for ticks from Binance...")
    st.stop()

bars = resample_ticks(ticks, timeframe)
st.sidebar.write("Bars:", len(bars))

if len(bars) < window:
    st.warning(f"Waiting for bars ({len(bars)} / {window})")
    st.stop()

pair = align_pair(bars, symbols[0], symbols[1])

hedge = rolling_hedge_ratio(pair, window)
spread = compute_spread(pair, hedge)
z = zscore(spread, window)
corr = rolling_correlation(pair, window)

c1, c2, c3 = st.columns(3)
c1.metric("Hedge", round(float(hedge.iloc[-1]), 3))
c2.metric("Z", round(float(z.iloc[-1]), 2))
c3.metric("Corr", round(float(corr.iloc[-1]), 2))

st.subheader("Price Series")
st.line_chart(pair)

st.subheader("Spread")
st.line_chart(spread)

st.subheader("Z-Score")
st.line_chart(z)
