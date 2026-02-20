import hashlib
import hmac
import time
from typing import Any, Dict, Optional
from urllib.parse import urlencode

import requests

from bot.logging_config import setup_logger

logger = setup_logger("trading_bot.client")

TESTNET_BASE_URL = "https://testnet.binancefuture.com"


class BinanceAPIError(Exception):
    """Raised when Binance API returns an error response."""
    def __init__(self, code: int, message: str):
        self.code = code
        self.message = message
        super().__init__(f"Binance API Error [{code}]: {message}")


class BinanceClient:
    """
    Lightweight wrapper around Binance Futures Testnet REST API.
    Handles authentication (HMAC-SHA256 signature), request sending,
    and error handling.
    """

    def __init__(self, api_key: str, api_secret: str, base_url: str = TESTNET_BASE_URL):
        self.api_key = api_key
        self.api_secret = api_secret
        self.base_url = base_url.rstrip("/")
        self.session = requests.Session()
        self.session.headers.update({
            "X-MBX-APIKEY": self.api_key,
            "Content-Type": "application/json"
        })
        logger.info(f"BinanceClient initialized | Base URL: {self.base_url}")

    def _sign(self, params: Dict[str, Any]) -> str:
        """Generate HMAC-SHA256 signature for a parameter dict."""
        query_string = urlencode(params)
        signature = hmac.new(
            self.api_secret.encode("utf-8"),
            query_string.encode("utf-8"),
            hashlib.sha256
        ).hexdigest()
        return signature

    def _get_timestamp(self) -> int:
        return int(time.time() * 1000)

    def _request(
        self,
        method: str,
        endpoint: str,
        params: Optional[Dict[str, Any]] = None,
        signed: bool = True,
    ) -> Dict[str, Any]:
        """
        Generic request method.
        Signs the request if `signed=True` and handles error responses.
        """
        params = params or {}

        if signed:
            params["timestamp"] = self._get_timestamp()
            params["signature"] = self._sign(params)

        url = f"{self.base_url}{endpoint}"
        logger.debug(f"REQUEST | {method.upper()} {url} | params: { {k: v for k, v in params.items() if k != 'signature'} }")

        try:
            if method.upper() == "GET":
                response = self.session.get(url, params=params, timeout=10)
            elif method.upper() == "POST":
                response = self.session.post(url, params=params, timeout=10)
            elif method.upper() == "DELETE":
                response = self.session.delete(url, params=params, timeout=10)
            else:
                raise ValueError(f"Unsupported HTTP method: {method}")

            logger.debug(f"RESPONSE | status={response.status_code} | body={response.text[:500]}")

        except requests.exceptions.ConnectionError as e:
            logger.error(f"Network connection error: {e}")
            raise ConnectionError(f"Failed to connect to Binance Testnet. Check your internet connection.\nDetail: {e}")

        except requests.exceptions.Timeout:
            logger.error("Request timed out.")
            raise TimeoutError("Request to Binance Testnet timed out. Try again later.")

        except requests.exceptions.RequestException as e:
            logger.error(f"Unexpected request error: {e}")
            raise RuntimeError(f"Unexpected error during API request: {e}")

        # Parse response
        try:
            data = response.json()
        except Exception:
            logger.error(f"Failed to parse response JSON: {response.text}")
            raise RuntimeError(f"Non-JSON response from API: {response.text}")

        # Handle API-level errors
        if isinstance(data, dict) and "code" in data and data["code"] != 200:
            logger.error(f"API Error | code={data.get('code')} | msg={data.get('msg')}")
            raise BinanceAPIError(data["code"], data.get("msg", "Unknown error"))

        return data

    def get_server_time(self) -> Dict[str, Any]:
        """Ping the server and get server time (no auth needed)."""
        return self._request("GET", "/fapi/v1/time", signed=False)

    def get_account_info(self) -> Dict[str, Any]:
        """Get futures account information."""
        return self._request("GET", "/fapi/v2/account")

    def get_exchange_info(self, symbol: str) -> Dict[str, Any]:
        """Get exchange info for a specific symbol."""
        return self._request("GET", "/fapi/v1/exchangeInfo", params={"symbol": symbol}, signed=False)

    def place_order(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Place a new futures order."""
        return self._request("POST", "/fapi/v1/order", params=params)

    def get_order(self, symbol: str, order_id: int) -> Dict[str, Any]:
        """Query a specific order by ID."""
        return self._request("GET", "/fapi/v1/order", params={"symbol": symbol, "orderId": order_id})
