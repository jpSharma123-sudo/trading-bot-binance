from typing import Any, Dict, Optional

from bot.client import BinanceClient, BinanceAPIError
from bot.logging_config import setup_logger

logger = setup_logger("trading_bot.orders")


class OrderResult:
    """Structured representation of an order response."""

    def __init__(self, raw: Dict[str, Any]):
        self.raw = raw
        self.order_id = raw.get("orderId")
        self.symbol = raw.get("symbol")
        self.status = raw.get("status")
        self.side = raw.get("side")
        self.order_type = raw.get("type")
        self.orig_qty = raw.get("origQty")
        self.executed_qty = raw.get("executedQty")
        self.avg_price = raw.get("avgPrice") or raw.get("price")
        self.time_in_force = raw.get("timeInForce")
        self.update_time = raw.get("updateTime")

    def print_summary(self):
        """Print a clean formatted summary of the order result."""
        line = "=" * 55
        print(f"\n{line}")
        print("          ✅  ORDER PLACED SUCCESSFULLY")
        print(line)
        print(f"  Order ID       : {self.order_id}")
        print(f"  Symbol         : {self.symbol}")
        print(f"  Side           : {self.side}")
        print(f"  Type           : {self.order_type}")
        print(f"  Status         : {self.status}")
        print(f"  Quantity       : {self.orig_qty}")
        print(f"  Executed Qty   : {self.executed_qty}")
        print(f"  Avg Price      : {self.avg_price if self.avg_price != '0' else 'Pending'}")
        if self.time_in_force:
            print(f"  Time in Force  : {self.time_in_force}")
        print(f"{line}\n")


def place_market_order(
    client: BinanceClient,
    symbol: str,
    side: str,
    quantity: float,
) -> OrderResult:
    """Place a MARKET order on Binance Futures Testnet."""
    params = {
        "symbol": symbol,
        "side": side,
        "type": "MARKET",
        "quantity": quantity,
    }

    logger.info(f"Placing MARKET order | symbol={symbol} | side={side} | qty={quantity}")
    print(f"\n📤 Sending MARKET order request...")
    print(f"   Symbol   : {symbol}")
    print(f"   Side     : {side}")
    print(f"   Quantity : {quantity}")

    response = client.place_order(params)
    logger.info(f"MARKET order placed successfully | orderId={response.get('orderId')} | status={response.get('status')}")
    return OrderResult(response)


def place_limit_order(
    client: BinanceClient,
    symbol: str,
    side: str,
    quantity: float,
    price: float,
    time_in_force: str = "GTC",
) -> OrderResult:
    """Place a LIMIT order on Binance Futures Testnet."""
    params = {
        "symbol": symbol,
        "side": side,
        "type": "LIMIT",
        "quantity": quantity,
        "price": price,
        "timeInForce": time_in_force,
    }

    logger.info(
        f"Placing LIMIT order | symbol={symbol} | side={side} | qty={quantity} | price={price} | tif={time_in_force}"
    )
    print(f"\n📤 Sending LIMIT order request...")
    print(f"   Symbol         : {symbol}")
    print(f"   Side           : {side}")
    print(f"   Quantity       : {quantity}")
    print(f"   Price          : {price}")
    print(f"   Time in Force  : {time_in_force}")

    response = client.place_order(params)
    logger.info(f"LIMIT order placed successfully | orderId={response.get('orderId')} | status={response.get('status')}")
    return OrderResult(response)


def place_stop_market_order(
    client: BinanceClient,
    symbol: str,
    side: str,
    quantity: float,
    stop_price: float,
) -> OrderResult:
    """Place a STOP_MARKET (bonus) order on Binance Futures Testnet."""
    params = {
        "symbol": symbol,
        "side": side,
        "type": "STOP_MARKET",
        "quantity": quantity,
        "stopPrice": stop_price,
    }

    logger.info(
        f"Placing STOP_MARKET order | symbol={symbol} | side={side} | qty={quantity} | stopPrice={stop_price}"
    )
    print(f"\n📤 Sending STOP_MARKET order request...")
    print(f"   Symbol     : {symbol}")
    print(f"   Side       : {side}")
    print(f"   Quantity   : {quantity}")
    print(f"   Stop Price : {stop_price}")

    response = client.place_order(params)
    logger.info(f"STOP_MARKET order placed | orderId={response.get('orderId')} | status={response.get('status')}")
    return OrderResult(response)


def dispatch_order(
    client: BinanceClient,
    symbol: str,
    side: str,
    order_type: str,
    quantity: float,
    price: Optional[float] = None,
    stop_price: Optional[float] = None,
    time_in_force: str = "GTC",
) -> OrderResult:
    """Route order to the correct placement function based on type."""
    if order_type == "MARKET":
        return place_market_order(client, symbol, side, quantity)
    elif order_type == "LIMIT":
        return place_limit_order(client, symbol, side, quantity, price, time_in_force)
    elif order_type == "STOP_MARKET":
        return place_stop_market_order(client, symbol, side, quantity, stop_price)
    else:
        raise ValueError(f"Unsupported order type: {order_type}")
