"""CLI entry point for the Binance Futures Testnet trading bot."""
from __future__ import annotations

import argparse
import sys
from typing import Any

from dotenv import load_dotenv

from bot.client import BinanceFuturesClient, BinanceFuturesClientError
from bot.logging_config import setup_logger
from bot.orders import place_order
from bot.validators import ValidationError

logger = setup_logger("trading_bot.cli")


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(
        prog="trading-bot",
        description="Place MARKET/LIMIT orders on Binance Futures Testnet (USDT-M).",
    )
    p.add_argument("--symbol", required=True, help="Trading pair, e.g. BTCUSDT")
    p.add_argument("--side", required=True, choices=["BUY", "SELL", "buy", "sell"])
    p.add_argument(
        "--type",
        dest="order_type",
        required=True,
        choices=["MARKET", "LIMIT", "market", "limit"],
    )
    p.add_argument("--quantity", required=True, help="Order quantity (e.g. 0.001)")
    p.add_argument("--price", help="Limit price (required for LIMIT orders)")
    return p


def print_summary(args: argparse.Namespace) -> None:
    print("\n=== Order Request ===")
    print(f"  symbol   : {args.symbol.upper()}")
    print(f"  side     : {args.side.upper()}")
    print(f"  type     : {args.order_type.upper()}")
    print(f"  quantity : {args.quantity}")
    if args.price:
        print(f"  price    : {args.price}")
    print("=====================\n")


def print_response(resp: dict[str, Any]) -> None:
    print("=== Order Response ===")
    for key in ("orderId", "symbol", "status", "side", "type", "executedQty", "avgPrice", "price"):
        if key in resp:
            print(f"  {key:<12}: {resp[key]}")
    print("======================\n")


def main(argv: list[str] | None = None) -> int:
    load_dotenv()
    parser = build_parser()
    args = parser.parse_args(argv)
    print_summary(args)

    try:
        client = BinanceFuturesClient()
        resp = place_order(
            client,
            symbol=args.symbol,
            side=args.side,
            order_type=args.order_type,
            quantity=args.quantity,
            price=args.price,
        )
    except ValidationError as e:
        logger.error("Validation failed: %s", e)
        print(f"❌ Validation error: {e}", file=sys.stderr)
        return 2
    except BinanceFuturesClientError as e:
        logger.error("Binance error: %s", e)
        print(f"❌ Binance error: {e}", file=sys.stderr)
        return 3
    except KeyboardInterrupt:
        print("\nInterrupted.", file=sys.stderr)
        return 130
    except Exception as e:  # pragma: no cover
        logger.exception("Unexpected error")
        print(f"❌ Unexpected error: {e}", file=sys.stderr)
        return 1

    print_response(resp)
    print("✅ Order submitted successfully.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
