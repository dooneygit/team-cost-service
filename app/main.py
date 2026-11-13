"""Team Cost Service — employer cost of record, per employee and per team."""

from __future__ import annotations

from decimal import Decimal

from fastapi import FastAPI, HTTPException

from app import costing, repository
from app.models import EmployeeCost, TeamCosts
from app.tracing import TracingMiddleware, configure_logging

configure_logging()

app = FastAPI(title="Team Cost Service", version="0.1.0")
app.add_middleware(TracingMiddleware)


@app.get("/health")
async def health() -> dict[str, str]:
    return {"status": "ok"}


@app.get("/employees/{employee_id}/cost", response_model=EmployeeCost)
async def get_employee_cost(employee_id: str) -> EmployeeCost:
    employee = repository.get_employee(employee_id)
    if employee is None:
        raise HTTPException(status_code=404, detail=f"Unknown employee '{employee_id}'")
    return await costing.employee_cost(employee)


@app.get("/teams/{team_id}/costs", response_model=TeamCosts)
async def get_team_costs(team_id: str) -> TeamCosts:
    team = repository.get_team(team_id)
    if team is None:
        raise HTTPException(status_code=404, detail=f"Unknown team '{team_id}'")

    employees = repository.list_team_employees(team_id)

    rows: list[EmployeeCost] = []
    for employee in employees:
        rows.append(await costing.employee_cost(employee))

    total = sum((row.total_cost for row in rows), Decimal("0"))

    return TeamCosts(
        team_id=team.id,
        team_name=team.name,
        employee_count=len(rows),
        employees=rows,
        total_cost=costing.money(total),
    )
