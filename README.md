# 🤖 Binance Futures Testnet Trading Bot

A clean, production-style Python CLI application that places **MARKET**, **LIMIT**, and **STOP_MARKET** orders on the [Binance Futures Testnet](https://testnet.binancefuture.com) (USDT-M). Built with proper separation of concerns, structured logging, and robust error handling.

---

## 📁 Project Structure

```
trading_bot/
├── bot/
│   ├── __init__.py
│   ├── client.py          # Binance REST API wrapper (auth + requests)
│   ├── orders.py          # Order placement logic + OrderResult model
│   ├── validators.py      # CLI input validation
│   └── logging_config.py  # Structured file + console logging
├── cli.py                 # CLI entry point (argparse)
├── logs/                  # Auto-created log files
├── requirements.txt
└── README.md
```

---

## ⚙️ Setup

### 1. Clone / unzip the project

```bash
cd trading_bot
```

### 2. Create a virtual environment (recommended)

```bash
python -m venv venv
source venv/bin/activate        # Linux/macOS
venv\Scripts\activate           # Windows
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Create a Binance Futures Testnet account

1. Visit: https://testnet.binancefuture.com
2. Register / log in with GitHub
3. Go to **API Management** → Generate API Key & Secret
4. Copy both values

### 5. Set environment variables

```bash
# Linux / macOS
export BINANCE_API_KEY="your_api_key_here"
export BINANCE_API_SECRET="your_api_secret_here"

# Windows (Command Prompt)
set BINANCE_API_KEY=your_api_key_here
set BINANCE_API_SECRET=your_api_secret_here

# Windows (PowerShell)
$env:BINANCE_API_KEY="your_api_key_here"
$env:BINANCE_API_SECRET="your_api_secret_here"
```

> **Tip:** You can also create a `.env` file and use `python-dotenv` if preferred.

---

## 🚀 How to Run

### Place a MARKET BUY order

```bash
python cli.py --symbol BTCUSDT --side BUY --type MARKET --quantity 0.01
```

### Place a LIMIT SELL order

```bash
python cli.py --symbol ETHUSDT --side SELL --type LIMIT --quantity 0.1 --price 2500
```

### Place a STOP_MARKET SELL order (Bonus)

```bash
python cli.py --symbol BTCUSDT --side SELL --type STOP_MARKET --quantity 0.01 --stop-price 41000
```

### With custom Time-in-Force (for LIMIT orders)

```bash
python cli.py --symbol BTCUSDT --side BUY --type LIMIT --quantity 0.01 --price 40000 --tif IOC
```

---

## 📋 CLI Arguments Reference

| Argument | Short | Required | Description |
|---|---|---|---|
| `--symbol` | `-s` | ✅ | Trading pair, e.g. `BTCUSDT` |
| `--side` | | ✅ | `BUY` or `SELL` |
| `--type` | `-t` | ✅ | `MARKET`, `LIMIT`, or `STOP_MARKET` |
| `--quantity` | `-q` | ✅ | Order quantity, e.g. `0.01` |
| `--price` | `-p` | LIMIT only | Limit price |
| `--stop-price` | | STOP_MARKET only | Stop trigger price |
| `--tif` | | No | Time-in-force: `GTC` (default), `IOC`, `FOK` |

---

## 📊 Sample Output

```
🤖 Binance Futures Testnet Trading Bot
=============================================
✅ Connected to Binance Futures Testnet

📤 Sending MARKET order request...
   Symbol   : BTCUSDT
   Side     : BUY
   Quantity : 0.01

=======================================================
          ✅  ORDER PLACED SUCCESSFULLY
=======================================================
  Order ID       : 4751823
  Symbol         : BTCUSDT
  Side           : BUY
  Type           : MARKET
  Status         : FILLED
  Quantity       : 0.01
  Executed Qty   : 0.01
  Avg Price      : 42318.50000
=======================================================
```

---

## 📝 Logging

- Logs are auto-saved to `logs/trading_bot_YYYYMMDD.log`
- **File logs:** DEBUG level (full API request/response details)
- **Console logs:** INFO level (clean status messages)
- All API errors, network failures, and exceptions are captured

---

## 🔍 Assumptions

- Only USDT-M (Linear) Futures contracts are supported
- `STOP_MARKET` uses contract price as the working type by default
- Testnet API keys are **different** from live Binance keys
- Quantity precision must match the symbol's lot size rules on Testnet (e.g., 0.001 BTC minimum)
- No leverage or margin setting is done via the bot (use the Testnet UI to configure)

---

## 🏗️ Architecture Decisions

| Layer | File | Responsibility |
|---|---|---|
| API Layer | `bot/client.py` | Raw HTTP, auth (HMAC-SHA256), error parsing |
| Business Layer | `bot/orders.py` | Order types, dispatch, result modeling |
| Validation Layer | `bot/validators.py` | Input sanitization and error messages |
| CLI Layer | `cli.py` | Argument parsing, user output, orchestration |
| Logging | `bot/logging_config.py` | Single-setup logger, file + console handlers |

---

## 📦 Dependencies

```
requests>=2.31.0
```

> No `python-binance` library is used — all API calls are made via direct REST with `requests`.

---

## ✅ Bonus Features Implemented

- **STOP_MARKET** order type (third order type as bonus)
- Validation messages with helpful guidance on fix
- Structured log format with timestamps, severity, and module names

---

## 📩 Submission

- Log files included in `logs/` directory (MARKET + LIMIT + STOP_MARKET runs)
- All source code is in this repository
