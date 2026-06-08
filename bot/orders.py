from __future__ import annotations

from typing import Any

from bot import acid, validators
from bot.logging_config import get_logger


logger = get_logger(__name__)


def place_order(
    client: Any,
    symbol: str,
    side: str,
    order_type: str,
    quantity: float | str,
    price: float | str | None = None,
) -> dict[str, Any]:
    normalized = validators.validate_order_input(symbol, side, order_type, quantity, price)

    payload: dict[str, Any] = {
        "symbol": normalized["symbol"],
        "side": normalized["side"],
        "type": normalized["order_type"],
        "quantity": normalized["quantity"],
    }

    if normalized["order_type"] == "LIMIT":
        payload["price"] = normalized["price"]
        payload["timeInForce"] = "GTC"

    logger.info(
        "Placing order: symbol=%s side=%s type=%s quantity=%s",
        payload["symbol"],
        payload["side"],
        payload["type"],
        payload["quantity"],
    )

    response = acid.acid_place_order(client, **payload)
    logger.info(
        "Order placed: orderId=%s status=%s executedQty=%s avgPrice=%s",
        response.get("orderId"),
        response.get("status"),
        response.get("executedQty"),
        response.get("avgPrice"),
    )
    return response

