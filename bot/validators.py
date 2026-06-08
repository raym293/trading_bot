from __future__ import annotations

from bot.logging_config import get_logger


logger = get_logger(__name__)


def validate_order_input(
    symbol: str,
    side: str,
    order_type: str,
    quantity: float | str,
    price: float | str | None = None,
) -> dict[str, str | float | None]:
    """Validate and normalize order input."""
    try:
        normalized_symbol = _validate_symbol(symbol)
        normalized_side = _validate_side(side)
        normalized_type = _validate_order_type(order_type)
        normalized_quantity = _validate_positive_float(quantity, "quantity")
        normalized_price = _validate_price(normalized_type, price)
    except ValueError as exc:
        logger.info("Validation error: %s", exc)
        raise

    return {
        "symbol": normalized_symbol,
        "side": normalized_side,
        "order_type": normalized_type,
        "quantity": normalized_quantity,
        "price": normalized_price,
    }


def _validate_symbol(symbol: str) -> str:
    if symbol is None or not str(symbol).strip():
        raise ValueError("symbol must be non-empty")
    return str(symbol).strip().upper()


def _validate_side(side: str) -> str:
    normalized = str(side).strip().upper()
    if normalized not in {"BUY", "SELL"}:
        raise ValueError("side must be BUY or SELL")
    return normalized


def _validate_order_type(order_type: str) -> str:
    normalized = str(order_type).strip().upper()
    if normalized not in {"MARKET", "LIMIT"}:
        raise ValueError("order_type must be MARKET or LIMIT")
    return normalized


def _validate_positive_float(value: float | str, field_name: str) -> float:
    try:
        numeric_value = float(value)
    except (TypeError, ValueError) as exc:
        raise ValueError(f"{field_name} must be numeric") from exc

    if numeric_value <= 0:
        raise ValueError(f"{field_name} must be positive")
    return numeric_value


def _validate_price(order_type: str, price: float | str | None) -> float | None:
    if order_type != "LIMIT":
        return None
    if price is None:
        raise ValueError("price is required for LIMIT orders")
    return _validate_positive_float(price, "price")

