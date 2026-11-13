"""Tests for the mocked downstream services."""

from __future__ import annotations

import time
from decimal import Decimal

import pytest

from app.services import common, fx_service, tax_rules_service


async def test_rules_are_returned_as_decimals():
    rules = await tax_rules_service.get_rules("DE")
    assert rules.currency == "EUR"
    assert rules.employer_contribution_pct == Decimal("0.1980")
    assert rules.contribution_cap == Decimal("14500.00")


async def test_rules_lookup_is_case_insensitive():
    assert (await tax_rules_service.get_rules("ca")).country == "CA"


async def test_fx_rate_round_trip_is_consistent():
    forward = await fx_service.get_rate("EUR", "CAD")
    backward = await fx_service.get_rate("CAD", "EUR")
    assert abs(forward * backward - Decimal("1")) < Decimal("0.0001")


async def test_each_downstream_call_costs_real_time():
    started = time.perf_counter()
    await fx_service.get_rate("USD", "BRL")
    assert time.perf_counter() - started >= common.MIN_LATENCY_S


async def test_downstream_failures_are_raised(monkeypatch: pytest.MonkeyPatch):
    monkeypatch.setenv("FLAKY_RATE", "1")
    common.reset_rng()
    with pytest.raises(common.DownstreamError):
        await tax_rules_service.get_rules("CA")


async def test_failures_are_reproducible_for_a_given_seed(monkeypatch: pytest.MonkeyPatch):
    monkeypatch.setenv("FLAKY_RATE", "0.5")

    async def run() -> list[bool]:
        common.reset_rng()
        outcomes = []
        for _ in range(8):
            try:
                await tax_rules_service.get_rules("CA")
                outcomes.append(True)
            except common.DownstreamError:
                outcomes.append(False)
        return outcomes

    first = await run()
    second = await run()
    assert first == second
    assert False in first
