"""
cli.py — CLI Entry Point for the Binance Futures Testnet Trading Bot

Usage:
    python cli.py --symbol BTCUSDT --side BUY --type MARKET --quantity 0.01
    python cli.py --symbol BTCUSDT --side SELL --type LIMIT --quantity 0.01 --price 30000
    python cli.py --symbol BTCUSDT --side SELL --type STOP_MARKET --quantity 0.01 --stop-price 29000

Environment Variables (required):
    BINANCE_API_KEY     — Your Binance Testnet API key
    BINANCE_API_SECRET  — Your Binance Testnet API secret
"""

import argparse
import os
import sys

from bot.client import BinanceClient, BinanceAPIError
from bot.logging_config import setup_logger
from bot.orders import dispatch_order
from bot.validators import (
    ValidationError,
    validate_order_type,
    validate_price,
    validate_quantity,
    validate_side,
    validate_stop_price,
    validate_symbol,
)

logger = setup_logger("trading_bot.cli")


def get_credentials() -> tuple[str, str]:
    """Read API credentials from environment variables."""
    api_key = os.environ.get("BINANCE_API_KEY", "").strip()
    api_secret = os.environ.get("BINANCE_API_SECRET", "").strip()

    if not api_key:
        print("❌ ERROR: BINANCE_API_KEY environment variable is not set.")
        print("   Export it: export BINANCE_API_KEY='your_key_here'")
        sys.exit(1)
    if not api_secret:
        print("❌ ERROR: BINANCE_API_SECRET environment variable is not set.")
        print("   Export it: export BINANCE_API_SECRET='your_secret_here'")
        sys.exit(1)

    return api_key, api_secret


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="trading_bot",
        description="🤖 Binance Futures Testnet Trading Bot",
        formatter_class=argparse.RawTextHelpFormatter,
        epilog="""
Examples:
  Market BUY:
    python cli.py --symbol BTCUSDT --side BUY --type MARKET --quantity 0.01

  Limit SELL:
    python cli.py --symbol ETHUSDT --side SELL --type LIMIT --quantity 0.1 --price 2000

  Stop-Market SELL (Bonus):
    python cli.py --symbol BTCUSDT --side SELL --type STOP_MARKET --quantity 0.01 --stop-price 29000
        """,
    )

    parser.add_argument(
        "--symbol", "-s",
        required=True,
        help="Trading pair symbol (e.g., BTCUSDT, ETHUSDT)"
    )
    parser.add_argument(
        "--side",
        required=True,
        choices=["BUY", "SELL"],
        help="Order side: BUY or SELL"
    )
    parser.add_argument(
        "--type", "-t",
        required=True,
        dest="order_type",
        choices=["MARKET", "LIMIT", "STOP_MARKET"],
        help="Order type: MARKET, LIMIT, or STOP_MARKET"
    )
    parser.add_argument(
        "--quantity", "-q",
        required=True,
        help="Order quantity (e.g., 0.01 for 0.01 BTC)"
    )
    parser.add_argument(
        "--price", "-p",
        default=None,
        help="Limit price (required for LIMIT orders)"
    )
    parser.add_argument(
        "--stop-price",
        default=None,
        dest="stop_price",
        help="Stop trigger price (required for STOP_MARKET orders)"
    )
    parser.add_argument(
        "--tif",
        default="GTC",
        choices=["GTC", "IOC", "FOK"],
        help="Time in force for LIMIT orders (default: GTC)"
    )

    return parser


def main():
    parser = build_parser()
    args = parser.parse_args()

    print("\n🤖 Binance Futures Testnet Trading Bot")
    print("=" * 45)

    # ── Validate all inputs ─────────────────────────
    try:
        symbol = validate_symbol(args.symbol)
        side = validate_side(args.side)
        order_type = validate_order_type(args.order_type)
        quantity = validate_quantity(args.quantity)
        price = validate_price(args.price, order_type)
        stop_price = validate_stop_price(args.stop_price, order_type)
    except ValidationError as e:
        print(f"\n❌ Validation Error: {e}")
        logger.error(f"Validation failed: {e}")
        sys.exit(1)

    logger.info(
        f"Validated input | symbol={symbol} | side={side} | type={order_type} | "
        f"qty={quantity} | price={price} | stop_price={stop_price}"
    )

    # ── Load API credentials ────────────────────────
    api_key, api_secret = get_credentials()
    client = BinanceClient(api_key=api_key, api_secret=api_secret)

    # ── Test connectivity ───────────────────────────
    try:
        server_time = client.get_server_time()
        logger.info(f"Connected to Binance Testnet | server_time={server_time}")
        print("✅ Connected to Binance Futures Testnet")
    except (ConnectionError, TimeoutError) as e:
        print(f"\n❌ Connection Error: {e}")
        logger.error(f"Connectivity check failed: {e}")
        sys.exit(1)

    # ── Place order ─────────────────────────────────
    try:
        result = dispatch_order(
            client=client,
            symbol=symbol,
            side=side,
            order_type=order_type,
            quantity=quantity,
            price=price,
            stop_price=stop_price,
            time_in_force=args.tif,
        )
        result.print_summary()

    except BinanceAPIError as e:
        print(f"\n❌ Binance API Error [{e.code}]: {e.message}")
        logger.error(f"Order failed with API error: code={e.code}, msg={e.message}")
        sys.exit(1)

    except (ConnectionError, TimeoutError) as e:
        print(f"\n❌ Network Error: {e}")
        logger.error(f"Order failed with network error: {e}")
        sys.exit(1)

    except Exception as e:
        print(f"\n❌ Unexpected Error: {e}")
        logger.exception(f"Unexpected error during order placement: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
