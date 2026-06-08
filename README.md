# Binance Futures Testnet Trading Bot

Small CLI trading bot for placing Binance Futures testnet `MARKET` and `LIMIT` orders with validation, structured logging, and ACID-inspired order handling.

## Setup

1. Create and activate a virtual environment.
2. Install dependencies:

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

3. Copy `.env.example` to `.env` and fill in Binance Futures testnet credentials:

```bash
BINANCE_API_KEY=your_testnet_api_key
BINANCE_API_SECRET=your_testnet_api_secret
```

API keys are loaded from environment variables only. Do not hardcode credentials.

## Usage

Default INFO logging:

```bash
python3 cli.py place-order --symbol BTCUSDT --side BUY --type MARKET --quantity 0.001
```

Quiet mode, showing errors only:

```bash
python3 cli.py place-order --symbol BTCUSDT --side SELL --type LIMIT --quantity 0.001 --price 50000 --verbosity 0
```

Verbose DEBUG mode:

```bash
python3 cli.py place-order --symbol BTCUSDT --side BUY --type MARKET --quantity 0.001 --verbosity 2
```

## Logging Levels

| Verbosity | Console output | File output |
| --- | --- | --- |
| `0` | ERROR only | DEBUG and above |
| `1` | INFO and ERROR | DEBUG and above |
| `2` | DEBUG, INFO, ERROR | DEBUG and above |

Logs are written to `logs/trading_bot.log`. Successful order responses are appended as JSON lines to `logs/orders_history.jsonl`.

## ACID Handling

Order placement uses an ACID-inspired wrapper. It validates input before calling Binance, holds `logs/order.lock` while submitting an order and writing the result, never reports success unless the API response contains `orderId`, and durably appends the full successful response to `logs/orders_history.jsonl`.

## Validation Checks

The CLI rejects missing `LIMIT` prices, invalid sides, unsupported order types, non-numeric quantities, and non-positive quantities or prices with graceful error messages.

## Tests

```bash
.venv/bin/python -m unittest discover -s tests
```

## Assumptions

- The bot targets Binance Futures testnet only: `https://testnet.binancefuture.com`.
- Only `MARKET` and `LIMIT` orders are implemented.
- `.env` is ignored by Git; `.env.example` is safe to commit.
- `logs/trading_bot.log` and `logs/orders_history.jsonl` are intentionally included for submission.
