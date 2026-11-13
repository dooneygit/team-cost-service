"""Mocked FX service (stands in for the Pebl treasury rate feed)."""

from __future__ import annotations

from decimal import Decimal

from app.services.common import remote_call

# Indicative mid-market rates expressed per 1 USD.
_PER_USD: dict[str, Decimal] = {
    "USD": Decimal("1"),
    "CAD": Decimal("1.3720"),
    "BRL": Decimal("5.4150"),
    "EUR": Decimal("0.9185"),
    "GBP": Decimal("0.7840"),
}

SUPPORTED_CURRENCIES = tuple(sorted(_PER_USD))


async def get_rate(from_currency: str, to_currency: str) -> Decimal:
    """Fetch the rate that converts 1 unit of `from_currency` into `to_currency`."""
    await remote_call("fx_service", f"get_rate({from_currency},{to_currency})")
    source = _PER_USD[from_currency.upper()]
    target = _PER_USD[to_currency.upper()]
    return target / source
