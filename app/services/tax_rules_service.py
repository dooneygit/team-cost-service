"""Mocked statutory-rules service (stands in for the Pebl compliance API)."""

from __future__ import annotations

import json
from dataclasses import dataclass
from decimal import Decimal
from pathlib import Path

from app.services.common import remote_call

_RULES_PATH = Path(__file__).resolve().parents[1] / "data" / "country_rules.json"


@dataclass(frozen=True)
class CountryRules:
    country: str
    currency: str
    employer_contribution_pct: Decimal
    contribution_cap: Decimal
    flat_benefits: Decimal
    platform_fee: Decimal


def _load() -> dict[str, CountryRules]:
    raw = json.loads(_RULES_PATH.read_text(encoding="utf-8"))
    return {
        code: CountryRules(
            country=row["country"],
            currency=row["currency"],
            employer_contribution_pct=Decimal(row["employer_contribution_pct"]),
            contribution_cap=Decimal(row["contribution_cap"]),
            flat_benefits=Decimal(row["flat_benefits"]),
            platform_fee=Decimal(row["platform_fee"]),
        )
        for code, row in raw.items()
    }


_RULES = _load()

SUPPORTED_COUNTRIES = tuple(sorted(_RULES))


async def get_rules(country: str) -> CountryRules:
    """Fetch the employer-cost rules that apply in `country`."""
    await remote_call("tax_rules_service", f"get_rules({country})")
    return _RULES[country.upper()]
