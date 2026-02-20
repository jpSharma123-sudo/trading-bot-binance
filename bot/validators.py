from typing import Optional

VALID_SIDES = {"BUY", "SELL"}
VALID_ORDER_TYPES = {"MARKET", "LIMIT", "STOP_MARKET"}

class ValidationError(Exception):
    """Raised when user input fails validation."""
    pass


def validate_symbol(symbol: str) -> str:
    """Validate and normalize trading symbol."""
    symbol = symbol.strip().upper()
    if not symbol:
        raise ValidationError("Symbol cannot be empty.")
    if not symbol.isalnum():
        raise ValidationError(f"Invalid symbol '{symbol}'. Use alphanumeric only (e.g., BTCUSDT).")
    if len(symbol) < 5:
        raise ValidationError(f"Symbol '{symbol}' seems too short. Example: BTCUSDT")
    return symbol


def validate_side(side: str) -> str:
    """Validate order side (BUY or SELL)."""
    side = side.strip().upper()
    if side not in VALID_SIDES:
        raise ValidationError(f"Invalid side '{side}'. Must be one of: {', '.join(VALID_SIDES)}")
    return side


def validate_order_type(order_type: str) -> str:
    """Validate order type."""
    order_type = order_type.strip().upper()
    if order_type not in VALID_ORDER_TYPES:
        raise ValidationError(
            f"Invalid order type '{order_type}'. Must be one of: {', '.join(VALID_ORDER_TYPES)}"
        )
    return order_type


def validate_quantity(quantity: str) -> float:
    """Validate order quantity."""
    try:
        qty = float(quantity)
    except ValueError:
        raise ValidationError(f"Invalid quantity '{quantity}'. Must be a positive number.")
    if qty <= 0:
        raise ValidationError(f"Quantity must be greater than 0. Got: {qty}")
    return qty


def validate_price(price: Optional[str], order_type: str) -> Optional[float]:
    """Validate price — required for LIMIT and STOP_MARKET orders."""
    if order_type == "MARKET":
        return None  # price not needed for market orders

    if price is None or str(price).strip() == "":
        raise ValidationError(f"Price is required for {order_type} orders.")

    try:
        p = float(price)
    except ValueError:
        raise ValidationError(f"Invalid price '{price}'. Must be a positive number.")
    if p <= 0:
        raise ValidationError(f"Price must be greater than 0. Got: {p}")
    return p


def validate_stop_price(stop_price: Optional[str], order_type: str) -> Optional[float]:
    """Validate stop price — required for STOP_MARKET orders."""
    if order_type != "STOP_MARKET":
        return None

    if stop_price is None or str(stop_price).strip() == "":
        raise ValidationError("Stop price is required for STOP_MARKET orders.")

    try:
        sp = float(stop_price)
    except ValueError:
        raise ValidationError(f"Invalid stop price '{stop_price}'. Must be a positive number.")
    if sp <= 0:
        raise ValidationError(f"Stop price must be greater than 0. Got: {sp}")
    return sp
