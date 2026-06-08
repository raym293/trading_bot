from __future__ import annotations

import json
import logging
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from bot import acid
from bot.orders import place_order
from bot.validators import validate_order_input


class SuccessfulClient:
    def place_order(self, **kwargs):
        return {
            "orderId": 12345,
            "symbol": kwargs["symbol"],
            "status": "NEW",
            "executedQty": "0",
            "avgPrice": "0",
        }


class MissingOrderIdClient:
    def place_order(self, **kwargs):
        return {
            "symbol": kwargs["symbol"],
            "status": "NEW",
        }


class OrderFlowTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        logging.disable(logging.CRITICAL)

    @classmethod
    def tearDownClass(cls):
        logging.disable(logging.NOTSET)

    def test_validate_order_input_normalizes_values(self):
        result = validate_order_input("btcusdt", "buy", "limit", "0.001", "50000")

        self.assertEqual(result["symbol"], "BTCUSDT")
        self.assertEqual(result["side"], "BUY")
        self.assertEqual(result["order_type"], "LIMIT")
        self.assertEqual(result["quantity"], 0.001)
        self.assertEqual(result["price"], 50000.0)

    def test_successful_order_is_written_to_history(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            temp_path = Path(temp_dir)
            history_path = temp_path / "orders_history.jsonl"

            with patch.object(acid, "LOG_DIR", temp_path), patch.object(
                acid, "ORDER_LOCK", temp_path / "order.lock"
            ), patch.object(acid, "ORDER_HISTORY", history_path):
                response = place_order(
                    SuccessfulClient(),
                    symbol="btcusdt",
                    side="buy",
                    order_type="market",
                    quantity="0.001",
                )

            self.assertEqual(response["orderId"], 12345)
            history_lines = history_path.read_text(encoding="utf-8").splitlines()
            self.assertEqual(len(history_lines), 1)
            self.assertEqual(json.loads(history_lines[0])["orderId"], 12345)

    def test_missing_order_id_is_not_reported_as_success(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            temp_path = Path(temp_dir)
            history_path = temp_path / "orders_history.jsonl"

            with patch.object(acid, "LOG_DIR", temp_path), patch.object(
                acid, "ORDER_LOCK", temp_path / "order.lock"
            ), patch.object(acid, "ORDER_HISTORY", history_path):
                with self.assertRaises(ValueError):
                    place_order(
                        MissingOrderIdClient(),
                        symbol="BTCUSDT",
                        side="BUY",
                        order_type="MARKET",
                        quantity="0.001",
                    )

            self.assertFalse(history_path.exists())


if __name__ == "__main__":
    unittest.main()
