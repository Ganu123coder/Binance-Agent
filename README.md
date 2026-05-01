# Binance Futures Testnet Trading Bot

A small, well-structured Python CLI to place **MARKET** and **LIMIT** orders on the
[Binance USDT-M Futures Testnet](https://testnet.binancefuture.com).

## Features

- ✅ Place **MARKET** and **LIMIT** orders (BUY / SELL)
- ✅ CLI input validation (symbol, side, type, quantity, price)
- ✅ Clean separation: API client layer (`bot/client.py`) vs CLI layer (`cli.py`)
- ✅ Rotating file logger (`logs/bot.log`) — requests, responses, and errors
- ✅ Robust exception handling for invalid input, API errors, and network failures

## Project structure

```
trading_bot/
├── bot/
│   ├── __init__.py
│   ├── client.py           # Binance client wrapper (testnet)
│   ├── orders.py           # order placement logic
│   ├── validators.py       # input validation
│   └── logging_config.py   # rotating file + console logger
├── cli.py                  # CLI entry point (argparse)
├── logs/                   # bot.log lives here at runtime
├── requirements.txt
├── .env.example
└── README.md
```

## Setup

1. **Create a Binance Futures Testnet account** at <https://testnet.binancefuture.com>
   and generate an **API Key + Secret** (top-right account icon → API Key).
2. **Clone / unzip** this project, then:

   ```bash
   python -m venv .venv
   source .venv/bin/activate         # Windows: .venv\Scripts\activate
   pip install -r requirements.txt
   ```

3. **Configure credentials** — copy `.env.example` to `.env` and fill in:

   ```
   BINANCE_API_KEY=xxxxxxxxxxxxxxxxxxxx
   BINANCE_API_SECRET=xxxxxxxxxxxxxxxxxxxx
   ```

   Or export them as environment variables instead of using a `.env` file.

## Usage

```bash
# MARKET BUY 0.001 BTC
python cli.py --symbol BTCUSDT --side BUY --type MARKET --quantity 0.001

# LIMIT SELL 0.01 ETH at 4000 USDT
python cli.py --symbol ETHUSDT --side SELL --type LIMIT --quantity 0.01 --price 4000

# Help
python cli.py --help
```

### Example output

```
=== Order Request ===
  symbol   : BTCUSDT
  side     : BUY
  type     : MARKET
  quantity : 0.001
=====================

=== Order Response ===
  orderId     : 123456789
  symbol      : BTCUSDT
  status      : FILLED
  side        : BUY
  type        : MARKET
  executedQty : 0.001
  avgPrice    : 67432.10
======================

✅ Order submitted successfully.
```

## Logging

All API requests, responses, and errors are written to `logs/bot.log`
(rotating, 2 MB × 3 backups) **and** echoed to the console.

Sample log lines:

```
2026-05-01 10:12:33 | INFO    | bot.client | Initialized Binance Futures client against https://testnet.binancefuture.com
2026-05-01 10:12:33 | INFO    | bot.orders | Submitting order: {'symbol': 'BTCUSDT', 'side': 'BUY', 'type': 'MARKET', 'quantity': '0.001'}
2026-05-01 10:12:33 | INFO    | bot.client | REQUEST futures_create_order params={'symbol': 'BTCUSDT', ...}
2026-05-01 10:12:34 | INFO    | bot.client | RESPONSE {'orderId': 123456789, 'status': 'FILLED', ...}
```

## Exit codes

| Code | Meaning              |
|------|----------------------|
| 0    | Success              |
| 2    | Validation error     |
| 3    | Binance / API error  |
| 1    | Unexpected error     |
| 130  | Interrupted (Ctrl-C) |

## Assumptions

- The bot targets the **USDT-M Futures Testnet** only (base URL `https://testnet.binancefuture.com`).
- Symbols and quantities must already meet the exchange's lot-size / tick-size filters
  (the bot does not auto-round).
- `LIMIT` orders are submitted with `timeInForce=GTC`.
- One order per CLI invocation (designed for scripting / scheduling).

## Troubleshooting

- **`Missing BINANCE_API_KEY ...`** → create `.env` from `.env.example` or export the vars.
- **`-2015 Invalid API-key, IP, or permissions`** → make sure you generated the keys on
  the *Futures* testnet (not spot), and that "Enable Futures" is checked.
- **`-1111 Precision is over the maximum`** → reduce decimals in `--quantity` / `--price`
  to match the symbol's filters.
