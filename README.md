# 📈 Real-Time Mean-Reversion Monitor
**Quantitative Developer Evaluation Assignment**

A production-ready analytical dashboard designed for traders and researchers. This application implements a full real-time pipeline: from high-frequency WebSocket ingestion to rolling OLS-based statistical arbitrage analytics and interactive visualization.

---

## 🚀 Quick Start

### **1. Install Dependencies**
Ensure you have Python installed, then run:
```bash

pip install pandas streamlit numpy statsmodels scipy plotly

2. Run Application

To launch the dashboard, use the Streamlit CLI command:

streamlit run app.py

Note: The app will automatically initialize the data ingestion thread and database connection upon launch.

🏗 System Architecture

The application is built on a modular three-tier architecture to ensure low-latency data processing and high UI responsiveness.

Data Pipeline
Ingestion: A threaded BinanceFuturesIngestor manages persistent, real-time WebSocket streams to avoid UI blocking.

Processing: Ticks are normalized and resampled (1s, 1m, 5m) using a Forward-Fill (ffill) strategy to accurately align asynchronous trade data between different assets.

Storage: High-frequency tick data is persisted to a local SQLite database (market_data.db) for historical analysis.

🔬 Quantitative Methodology
1. Rolling Hedge Ratio (OLS)
Instead of a static beta, we calculate a dynamic hedge ratio using a rolling Ordinary Least Squares (OLS) regression window. This allows the strategy to adapt to changing market regimes and structural price drift between asset pairs.

2. Stationarity & Z-ScoreThe spread is transformed into a Z-Score to identify statistically significant overbought/oversold conditions:$|Z| > 2.0$: Potential entry signal (Mean-reversion expected).$|Z| < 0.5$: Potential exit signal (Convergence achieved).

🛠 Features
* Live Metrics: Real-time tracking of Beta, Correlation, and Z-Score updates every second.
* Interactive Charts: Zoomable Plotly/Streamlit charts for Normalized Price Convergence, Spread, and Z-Score.
* Alerting: Dynamic UI notifications trigger automatically when signals breach $\pm 2.0$ standard deviations.
* Data Export: A dedicated sidebar button allows users to download the full time-series (including calculated Spread and Hedge Ratio) as a CSV for offline research.

🤖 AI Usage Transparency
This project utilized AI assistance (Gemini/ChatGPT) for the following specific tasks:

Concurrency Logic: Architecting the threaded buffer system to handle WebSocket streams without freezing the Streamlit frontend.

Matrix Math: Optimizing the rolling OLS regression calculation for real-time performance.

Documentation: Structuring the technical summary and architecture descriptions in this README.


📁 Project Structure

├── app.py                      # Main Streamlit Dashboard & UI Loop
├── analytics_core/             # Quantitative Engine
│   ├── hedge_ratio.py          # Rolling OLS Beta calculation
│   ├── pair_utils.py           # Data alignment & synchronization
│   ├── resample.py             # Tick-to-Bar aggregation
│   ├── spread.py               # Z-Score & Spread logic
│   └── stats.py                # Correlation & ADF tests
├── ingestion/                  # Data Connectors
│   └── binance_ws.py           # Async WebSocket Client
├── storage/                    # Persistence Layer
│   └── db.py                   # SQLite interface
└── data/                       
    └── market_data.db          # Local database file


    ![alt text](image-1.png)