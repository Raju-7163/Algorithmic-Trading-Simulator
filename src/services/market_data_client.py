import httpx
from decimal import Decimal, InvalidOperation

from src.core.config import settings


async def fetch_price(symbol: str) -> dict:
    """
    Fetch the latest price of a stock or cryptocurrency
    from the Twelve Data API.
    """

    if not symbol or not symbol.strip():
        raise ValueError("Symbol cannot be empty")

    if not settings.TWELVE_DATA_API_KEY:
        raise RuntimeError("Twelve Data API key is not configured")

    symbol = symbol.strip().upper()

    url = f"{settings.TWELVE_DATA_BASE_URL}/price"

    headers = {
        "Authorization": f"apikey {settings.TWELVE_DATA_API_KEY}"
    }

    params = {
        "symbol": symbol
    }

    timeout = httpx.Timeout(10.0)

    async with httpx.AsyncClient(timeout=timeout) as client:
        try:
            response = await client.get(
                url,
                headers=headers,
                params=params
            )

            response.raise_for_status()

        except httpx.TimeoutException as exc:
            raise RuntimeError("Market data API request timed out") from exc

        except httpx.HTTPStatusError as exc:
            if exc.response.status_code == 429:
                raise RuntimeError("Market data API rate limit exceeded") from exc

            raise RuntimeError(
                f"Market data API returned status {exc.response.status_code}"
            ) from exc

        except httpx.RequestError as exc:
            raise RuntimeError("Unable to connect to market data API") from exc

    try:
        data = response.json()
    except ValueError as exc:
        raise RuntimeError("Market data API returned invalid JSON") from exc

    if "status" in data and data["status"] == "error":
        message = data.get("message", "Unknown API error")
        raise RuntimeError(f"Market data API error: {message}")

    if "price" not in data:
        raise RuntimeError("Price information is missing from API response")

    try:
        price = Decimal(str(data["price"]))
    except (InvalidOperation, TypeError, ValueError) as exc:
        raise RuntimeError("Market data API returned an invalid price") from exc

    if not price.is_finite() or price <= 0:
        raise RuntimeError("Market data API returned a non-positive or invalid price")

    return {
        "symbol": symbol,
        "price": price,
        "source": "twelve_data"
    }