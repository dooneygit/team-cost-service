"""Employer-cost calculation."""

from __future__ import annotations

from decimal import ROUND_HALF_UP, Decimal

from app.models import Employee, EmployeeCost
from app.services import tax_rules_service

CENTS = Decimal("0.01")


def money(amount: Decimal) -> Decimal:
    return amount.quantize(CENTS, rounding=ROUND_HALF_UP)


async def employer_contributions(employee: Employee) -> Decimal:
    rules = await tax_rules_service.get_rules(employee.country)
    uncapped = employee.annual_salary * rules.employer_contribution_pct
    return money(min(uncapped, rules.contribution_cap))


async def benefits(employee: Employee) -> Decimal:
    rules = await tax_rules_service.get_rules(employee.country)
    return money(rules.flat_benefits)


async def platform_fee(employee: Employee) -> Decimal:
    rules = await tax_rules_service.get_rules(employee.country)
    return money(rules.platform_fee)


async def employee_cost(employee: Employee) -> EmployeeCost:
    contributions = await employer_contributions(employee)
    benefit_cost = await benefits(employee)
    fee = await platform_fee(employee)
    base = money(employee.annual_salary)

    return EmployeeCost(
        employee_id=employee.id,
        name=employee.name,
        country=employee.country,
        currency=employee.currency,
        base_salary=base,
        employer_contributions=contributions,
        benefits=benefit_cost,
        platform_fee=fee,
        total_cost=base + contributions + benefit_cost + fee,
    )
