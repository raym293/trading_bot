from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from filelock import FileLock

from bot import validators
from bot.logging_config import get_logger


logger = get_logger(__name__)

LOG_DIR = Path("logs")
ORDER_LOCK = LOG_DIR / "order.lock"
ORDER_HISTORY = LOG_DIR / "orders_history.jsonl"


def acid_place_order(client: Any, **order_params: Any) -> dict[str, Any]:
    """Place an order with atomicity, consistency, isolation, and durability checks."""
    LOG_DIR.mkdir(parents=True, exist_ok=True)

    validators.validate_order_input(
        symbol=order_params.get("symbol"),
        side=order_params.get("side"),
        order_type=order_params.get("type"),
        quantity=order_params.get("quantity"),
        price=order_params.get("price"),
    )

    response: dict[str, Any] | None = None
    with FileLock(str(ORDER_LOCK)):
        try:
            response = client.place_order(**order_params)
            order_id = response.get("orderId")
            if not order_id:
                logger.error("Order response missing orderId: %s", json.dumps(response, default=str))
                raise ValueError("order response did not include orderId")

            _validate_order_response(response)
            _append_order_history(response)
            return response
        except Exception:
            if response is not None:
                logger.error("Order placement failed after raw response: %s", json.dumps(response, default=str))
            raise
        finally:
            logger.debug("Order placement attempt finished")


def _validate_order_response(response: dict[str, Any]) -> None:
    if "status" not in response:
        raise ValueError("order response did not include status")
    if "symbol" not in response:
        raise ValueError("order response did not include symbol")


def _append_order_history(response: dict[str, Any]) -> None:
    with ORDER_HISTORY.open("a", encoding="utf-8") as history_file:
        history_file.write(json.dumps(response, separators=(",", ":"), default=str))
        history_file.write("\n")
        history_file.flush()

