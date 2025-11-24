# Ultimate Autonomous Crypto Trading System

This project is a scaffold for a modular, high-performance, local-first crypto trading system. It is designed for safety, extensibility, and full user control, operating in a simulated ("paper trading") mode by default. It does **not** execute real financial transactions.

Based on the architecture described in `description.md`, this system provides a robust framework for developing and testing automated trading strategies.

## System Architecture

The system is composed of several decoupled layers, each with a specific responsibility:

1.  **Market Observation**: Connects to data sources (simulated in this version) to watch for market events.
2.  **Data Normalization**: Cleans and standardizes raw data into consistent snapshots.
3.  **Analysis & Scoring**: Objectively evaluates market snapshots to score risk, momentum, and trust.
4.  **Strategy & Decision**: Applies user-defined rules to generate `BUY`, `SELL`, or `HOLD` recommendations.
5.  **Safety & Compliance**: A critical layer that enforces safety rules like spending caps and token denylists.
6.  **Execution Interface**: Simulates the outcome of a trade and presents a clear preview to the user.
7.  **Logging & Monitoring**: Provides detailed logs of all system activity.

For a complete overview, please see the `description.md` file.

## Getting Started

### Prerequisites

-   Python 3.10+
-   `pip` for package management

### Installation

1.  **Clone the repository:**
    ```bash
    git clone <repository-url>
    cd crypto-trader
    ```

2.  **Install dependencies:**
    The required Python packages are listed in `requirements.txt`.
    ```bash
    pip install -r requirements.txt
    ```

### Running the System

The system can be run directly from the command line. It will start in simulation mode, using the mock event stream defined in `config/default.yaml`.

```bash
python main.py
```

You will see output in your console as the system processes the simulated events, from initial observation to the final trade recommendation preview. All activity is also logged to `logs/trading_activity.log`.

## How to Extend the System

This scaffold is designed to be extended. The core logic is placeholder and should be replaced with real implementations.

### 1. Configure Your Strategy

Open `config/default.yaml` to get started.

-   **`market_observation`**: To run against live data, you would modify the `MarketObserver` class to connect to a real-time API or WebSocket and disable the `simulation` section.
-   **`analysis`**: Adjust the `scoring_weights` and `thresholds` to match your risk appetite.
-   **`strategy`**: This is where you define your trading logic. The `default_momentum` profile is a simple example. You can create new profiles and write complex conditions using data from the `analysis` and `snapshot` objects.
-   **`safety`**: **This is the most important section.** Configure your `spending_caps`, `token_denylist`, and other constraints to protect yourself.

### 2. Implement Real Logic

The placeholder logic is clearly marked with `TODO` comments in the source files. Key areas for extension include:

-   **`src/market_observation/observer.py`**: Replace the `_simulation_stream` with a real data feed.
-   **`src/data_normalization/normalizer.py`**: Implement real `_calculate_derived_metrics` like RSI, MACD, and VWAP using a library like `pandas-ta`.
-   **`src/analysis/scorer.py`**: Implement more sophisticated `_compute_risk_score`, `_compute_momentum_score`, and especially `_compute_trust_score`. The trust score is vital for avoiding scams and "rug pulls."
-   **`src/optional_ai_reasoning/ai_interface.py`**: If you have a local LLM, you can integrate it here to provide qualitative analysis.
-   **`src/execution/simulator.py`**: To enable real trading, you would create a new `execution/executor.py` module that interfaces with an exchange's API to sign and send transactions, but only after explicit user confirmation. **This is a high-risk step and should be done with extreme caution.**

### 3. Running Tests

A basic suite of unit and integration tests is included in the `tests/` directory. You can run them using Python's built-in `unittest` framework:

```bash
python -m unittest discover tests
```

It is highly recommended to add new tests for any new functionality you implement.

## Safety Warning

This software is provided as-is, for educational and research purposes. Automated trading is extremely risky. The authors are not responsible for any financial losses incurred. **Do not use this system with real money unless you fully understand the code and the risks involved.**
