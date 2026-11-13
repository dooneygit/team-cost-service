"""Unit tests for the cost calculation."""

from __future__ import annotations

from decimal import Decimal

from app import costing, repository


async def test_contributions_are_percentage_of_salary_below_the_cap():
    employee = repository.get_employee("e-001")
    assert await costing.employer_contributions(employee) == Decimal("18240.00")


async def test_contributions_are_capped():
    employee = repository.get_employee("e-007")
    assert await costing.employer_contributions(employee) == Decimal("20000.00")


async def test_contributions_round_half_up_to_cents():
    employee = repository.get_employee("e-016")
    assert await costing.employer_contributions(employee) == Decimal("13643.30")


async def test_country_rules_drive_benefits_and_fees():
    brazilian = repository.get_employee("e-012")
    assert await costing.benefits(brazilian) == Decimal("3200.00")
    assert await costing.platform_fee(brazilian) == Decimal("2400.00")


async def test_total_is_salary_plus_contributions_benefits_and_fee():
    employee = repository.get_employee("e-012")
    cost = await costing.employee_cost(employee)

    assert cost.employee_id == "e-012"
    assert cost.currency == "BRL"
    assert cost.employer_contributions == Decimal("40521.60")
    assert cost.total_cost == Decimal("197321.60")
    assert cost.total_cost == (
        cost.base_salary + cost.employer_contributions + cost.benefits + cost.platform_fee
    )


async def test_amounts_are_decimals_with_two_places():
    cost = await costing.employee_cost(repository.get_employee("e-016"))
    for amount in (
        cost.base_salary,
        cost.employer_contributions,
        cost.benefits,
        cost.platform_fee,
        cost.total_cost,
    ):
        assert isinstance(amount, Decimal)
        assert -amount.as_tuple().exponent <= 2
