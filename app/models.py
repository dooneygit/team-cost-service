"""API models for the Team Cost Service."""

from __future__ import annotations

from decimal import Decimal

from pydantic import BaseModel, ConfigDict
from pydantic.alias_generators import to_camel


class ApiModel(BaseModel):
    """Base for models that are part of the published response contract.

    Fields are declared in snake_case for Python and serialised in camelCase to
    match ``dashboard/types.ts``.
    """

    model_config = ConfigDict(alias_generator=to_camel, populate_by_name=True)


class Employee(BaseModel):
    id: str
    name: str
    team_id: str | None
    country: str
    annual_salary: Decimal
    currency: str


class Team(BaseModel):
    id: str
    name: str


class EmployeeCost(ApiModel):
    employee_id: str
    name: str
    country: str
    currency: str
    base_salary: Decimal
    employer_contributions: Decimal
    benefits: Decimal
    platform_fee: Decimal
    total_cost: Decimal


class TeamCosts(ApiModel):
    team_id: str
    team_name: str
    employee_count: int
    employees: list[EmployeeCost]
    total_cost: Decimal
