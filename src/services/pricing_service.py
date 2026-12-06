
import time

from src.services.market_data_client import fetch_price


# Cache successful prices for 30 seconds
CACHE_TTL = 30

# Store the latest successful price for each symbol
_price_cache = {}


async def get_price(symbol: str) -> dict:
    """
    Get market price with caching and fallback support.
    """

    if not symbol or not symbol.strip():
        raise ValueError("Symbol cannot be empty")

    symbol = symbol.strip().upper()

    current_time = time.monotonic()

    cached_data = _price_cache.get(symbol)

    # Return cached price if it is still fresh
    if cached_data:
        cached_price, cached_time = cached_data

        if current_time - cached_time < CACHE_TTL:
            return {
                **cached_price,
                "source": "cache"
            }

    try:
        # Fetch latest price from external API
        price_data = await fetch_price(symbol)

        # Store successful response in cache
        _price_cache[symbol] = (
            price_data.copy(),
            time.monotonic()
        )

        return price_data

    except RuntimeError:
        # Use previously cached price if API fails
        if cached_data:
            return {
                **cached_data[0],
                "source": "cache_fallback"
            }

        raise
