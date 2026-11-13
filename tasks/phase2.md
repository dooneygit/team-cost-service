# PEBL-4418 — Report a team's cost in one currency

**Reporter:** Marco (Customer Success)
**Priority:** P2

## Context

`GET /teams/{id}/costs` returns each employee's cost in their **local** currency,
and `totalCost` is the arithmetic sum of those local amounts. For team-1 that
adds Canadian dollars to Brazilian reais to euros, so the total on the invoice
summary is meaningless. Three customers have flagged it.

Finance always wants one reporting currency per view.

## Ask

Add an **optional** `currency` query parameter to `GET /teams/{id}/costs`:

```
GET /teams/team-1/costs?currency=USD
```

- When it is omitted, behaviour is unchanged (local currencies, as today).
- When it is supplied, every amount in the response — per employee and the team
  total — is converted into that currency using `fx_service.get_rate(from, to)`.
- Converted amounts are money: `Decimal`, half-up, 2 decimal places. No floats.
- The response must say which currency the numbers are in, so the dashboard can
  label the column. Extend the contract in `dashboard/types.ts` to match, and
  make `npm run dashboard team-1 USD` render it.
- An unsupported currency is a client error, not a 500.

There are no tests for this yet. Write them — we review tests as part of the
change.
