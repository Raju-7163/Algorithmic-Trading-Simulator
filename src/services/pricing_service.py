
import time

from src.services.market_data_client import fetch_price


# Cache successful prices for 30 seconds
CACHE_TTL = 30

# Store latest successful price for each symbol
_price_cache = {}


def get_cached_price(symbol: str):
    """Get cached price data for a symbol."""
    return _price_cache.get(symbol)


def save_cached_price(symbol: str, price_data: dict):
    """Save successful price data in cache."""
    _price_cache[symbol] = (
        price_data.copy(),
        time.monotonic()
    )


def get_fallback_price(cached_data: tuple) -> dict:
    """Return stale cached price when API fails."""
    return {
        **cached_data[0],
        "source": "cache_fallback",
        "is_stale": True
    }


async def get_price(symbol: str) -> dict:
    """
    Get market price with caching and fallback support.
    """

    if not symbol or not symbol.strip():
        raise ValueError("Symbol cannot be empty")

    symbol = symbol.strip().upper()

    current_time = time.monotonic()

    cached_data = get_cached_price(symbol)

    # Return cached price if it is fresh
    if cached_data:
        cached_price, cached_time = cached_data

        if current_time - cached_time < CACHE_TTL:
            return {
                **cached_price,
                "source": "cache",
                "is_stale": False
            }

    try:
        # Fetch latest price from external API
        price_data = await fetch_price(symbol)

        # Save successful response
        save_cached_price(symbol, price_data)

        return {
            **price_data,
            "is_stale": False
        }
    except RuntimeError:
        # Return stale cached price if API fails
        if cached_data:
            return get_fallback_price(cached_data)

        raise

