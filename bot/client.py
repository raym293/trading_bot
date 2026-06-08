from __future__ import annotations

import hashlib
import hmac
import time
from typing import Any
from urllib.parse import urlencode

import requests
from requests import RequestException

from bot.logging_config import get_logger


logger = get_logger(__name__)


class APIError(RuntimeError):
    """Raised when the Binance API request fails."""


class BinanceFuturesClient:
    BASE_URL = "https://testnet.binancefuture.com"

    def __init__(self, api_key: str, api_secret: str) -> None:
        if not api_key or not api_secret:
            raise ValueError("BINANCE_API_KEY and BINANCE_API_SECRET are required")
        self.api_key = api_key
        self.api_secret = api_secret.encode("utf-8")
        self.session = requests.Session()

    def _request(
        self,
        method: str,
        endpoint: str,
        params: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        request_params = dict(params or {})
        request_params["timestamp"] = int(time.time() * 1000)

        query_string = urlencode(request_params, doseq=True)
        signature = hmac.new(
            self.api_secret,
            query_string.encode("utf-8"),
            hashlib.sha256,
        ).hexdigest()
        request_params["signature"] = signature

        url = f"{self.BASE_URL}{endpoint}"
        headers = {"X-MBX-APIKEY": self.api_key}

        logger.debug("Binance request: method=%s endpoint=%s params=%s", method, endpoint, request_params)

        try:
            response = self.session.request(
                method=method,
                url=url,
                params=request_params,
                headers=headers,
                timeout=30,
            )
            logger.debug("Binance raw response: status=%s body=%s", response.status_code, response.text)
            response.raise_for_status()
            return response.json()
        except RequestException as exc:
            logger.error("Binance API request failed: %s", exc)
            raise APIError(str(exc)) from exc
        except ValueError as exc:
            logger.error("Binance API returned non-JSON response: %s", exc)
            raise APIError("Binance API returned non-JSON response") from exc

    def place_order(self, **kwargs: Any) -> dict[str, Any]:
        return self._request("POST", "/fapi/v1/order", kwargs)

