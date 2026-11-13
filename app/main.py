"""Team Cost Service — employer cost of record, per employee and per team."""

from __future__ import annotations

from decimal import Decimal

from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import JSONResponse

from app import costing, repository
from app.models import EmployeeCost, TeamCosts
from app.services import tax_rules_service
from app.services.tax_rules_service import UnsupportedCountryError
from app.tracing import TracingMiddleware, configure_logging

configure_logging()

app = FastAPI(title="Team Cost Service", version="0.1.0")
app.add_middleware(TracingMiddleware)


@app.exception_handler(UnsupportedCountryError)
async def unsupported_country_handler(
    request: Request, exc: UnsupportedCountryError
) -> JSONResponse:
    """A country we do not cover yet is a client error, not a server fault."""
    return JSONResponse(
        status_code=422,
        content={
            "detail": (
                f"Country '{exc.country}' is not supported yet. "
                f"Supported countries: {', '.join(tax_rules_service.SUPPORTED_COUNTRIES)}."
            ),
            "country": exc.country,
        },
    )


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
