"""In-memory store seeded from app/data/seed.json."""

from __future__ import annotations

import json
from pathlib import Path

from app.models import Employee, Team

_SEED_PATH = Path(__file__).resolve().parent / "data" / "seed.json"

_seed = json.loads(_SEED_PATH.read_text(encoding="utf-8"))

_TEAMS: dict[str, Team] = {row["id"]: Team(**row) for row in _seed["teams"]}
_EMPLOYEES: dict[str, Employee] = {row["id"]: Employee(**row) for row in _seed["employees"]}


def get_employee(employee_id: str) -> Employee | None:
    return _EMPLOYEES.get(employee_id)


def get_team(team_id: str) -> Team | None:
    return _TEAMS.get(team_id)


def list_team_employees(team_id: str) -> list[Employee]:
    return [e for e in _EMPLOYEES.values() if e.team_id == team_id]
