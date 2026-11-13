"""Contract tests for the HTTP API consumed by the TypeScript dashboard."""

from __future__ import annotations

from decimal import Decimal

EMPLOYEE_COST_FIELDS = {
    "employeeId",
    "name",
    "country",
    "currency",
    "baseSalary",
    "employerContributions",
    "benefits",
    "platformFee",
    "totalCost",
}


async def test_health(client):
    response = await client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


async def test_employee_cost_uses_the_published_camel_case_contract(client):
    response = await client.get("/employees/e-001/cost")
    assert response.status_code == 200

    body = response.json()
    assert set(body) == EMPLOYEE_COST_FIELDS
    assert body["employeeId"] == "e-001"
    assert body["baseSalary"] == "128000.00"
    assert body["employerContributions"] == "18240.00"
    assert body["platformFee"] == "600.00"
    assert body["totalCost"] == "148640.00"


async def test_team_costs_uses_the_published_camel_case_contract(client):
    response = await client.get("/teams/team-3/costs")
    assert response.status_code == 200

    body = response.json()
    assert set(body) == {"teamId", "teamName", "employeeCount", "employees", "totalCost"}
    assert body["teamId"] == "team-3"
    assert body["teamName"] == "Compliance"
    assert body["employeeCount"] == len(body["employees"]) == 8
    assert set(body["employees"][0]) == EMPLOYEE_COST_FIELDS
    assert Decimal(body["totalCost"]) == sum(
        Decimal(row["totalCost"]) for row in body["employees"]
    )


async def test_unsupported_country_is_a_client_error_not_a_500(client):
    response = await client.get("/employees/e-026/cost")
    assert response.status_code in (404, 422), response.text

    body = response.json()
    assert "JP" in str(body)


async def test_unknown_employee_returns_404(client):
    response = await client.get("/employees/e-999/cost")
    assert response.status_code == 404
    assert "e-999" in response.json()["detail"]


async def test_unknown_team_returns_404(client):
    response = await client.get("/teams/team-42/costs")
    assert response.status_code == 404
    assert "team-42" in response.json()["detail"]
