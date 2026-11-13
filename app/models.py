"""API models for the Team Cost Service."""

from __future__ import annotations

from decimal import Decimal

from pydantic import BaseModel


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


class EmployeeCost(BaseModel):
    employee_id: str
    name: str
    country: str
    currency: str
    base_salary: Decimal
    employer_contributions: Decimal
    benefits: Decimal
    platform_fee: Decimal
    total_cost: Decimal


class TeamCosts(BaseModel):
    team_id: str
    team_name: str
    employee_count: int
    employees: list[EmployeeCost]
    total_cost: Decimal
