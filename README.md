# Team Cost Service

Internal service that answers one question: **what does an employee, or a
whole team, actually cost us per year?** Gross salary is the easy part — on top
of it sit statutory employer contributions (capped per country), flat benefits,
and the platform fee. The rules differ per country, so the service calls
out to the compliance and treasury systems for them.

A small TypeScript dashboard consumes the API and prints a per-team table.

## Layout

```
app/
  main.py                      FastAPI app: the two endpoints
  models.py                    Pydantic v2 request/response models
  costing.py                   the cost calculation (Decimal)
  repository.py                in-memory store over data/seed.json
  tracing.py                   per-request timing middleware
  data/seed.json               3 teams, 26 employees
  data/country_rules.json      per-country contribution %, cap, benefits, fee
  services/
    tax_rules_service.py       mocked compliance API  (async, slow, flaky)
    fx_service.py              mocked treasury rates  (async, slow, flaky)
    common.py                  simulated latency + failures
tests/                         pytest + pytest-asyncio
scripts/measure_latency.py     p50 / p95 / error rate for the team endpoint
dashboard/
  types.ts                     the published response contract
  dashboard.ts                 fetches a team and prints a table
tasks/                         the tickets you'll be working from
```

## Endpoints

| Endpoint | Returns |
| --- | --- |
| `GET /health` | liveness |
| `GET /employees/{id}/cost` | one employee's cost breakdown |
| `GET /teams/{id}/costs` | per-employee breakdown + team total |

Teams are `team-1` (Platform), `team-2` (Payments), `team-3` (Compliance).
Employees are `e-001` … `e-026`. Countries covered by the rules service: `CA`,
`BR`, `DE`.

Money is `Decimal` end to end and serialises as a JSON **string** (`"148640.00"`)
so cents survive the trip.

## Setup

### Python (3.11+)

macOS / Linux:

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

Windows (PowerShell):

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

### Node (18+)

```bash
npm install
```

## Run

Start the API (leave it running):

```bash
uvicorn app.main:app --reload
```

Tests:

```bash
pytest
```

Dashboard (needs the API running):

```bash
npm run dashboard            # defaults to team-1
npm run dashboard team-2
npm run typecheck
```

Latency check (needs the API running):

```bash
python scripts/measure_latency.py --n 10 --team team-1
```
