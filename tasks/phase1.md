# PEBL-4412 — Dashboard shows `undefined` for every cost column

**Reporter:** Priya (Workforce Analytics)
**Priority:** P1 — customer-facing demo on Thursday

## What happened

We pointed the new team-cost dashboard at the Team Cost Service this morning. The
request succeeds (HTTP 200, and the rows render), but nearly every money column prints
`undefined`:

```
$ npm run dashboard team-1

undefined (undefined) — undefined employees
EMPLOYEE   NAME               CC           SALARY      CONTRIB   BENEFITS       FEE          TOTAL
-----------------------------------------------------------------------------------------------
undefined  Avery Nguyen       CA        undefined    undefined    1800.00 undefined      undefined
undefined  Bruno Carvalho     BR        undefined    undefined    3200.00 undefined      undefined
...
TOTAL COST: undefined
fetched in 5847 ms
```

The dashboard is typed against the contract we published to the frontend team
(`dashboard/types.ts`) and nobody has touched it. Our other Pebl services return
the same shape as those types.

## Second thing, same ticket

While seeding Japan we hit this. `e-026` is onboarded in `JP`, which the rules
service doesn't cover yet:

```
$ curl -i localhost:8000/employees/e-026/cost
HTTP/1.1 500 Internal Server Error
```

A country we don't support yet is not a server fault — the client needs a
response it can act on, and support needs to see which country failed. Right now
the only clue is a stack trace in our logs.

## Definition of done

- `pytest` is green.
- `npm run dashboard team-1` prints real numbers.
- An employee in an unsupported country gets a clear 4xx that names the country.

The failing tests in `tests/test_api_contract.py` describe the expected
behaviour — start there.
