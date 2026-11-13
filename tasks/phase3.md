# PEBL-4425 — Team cost endpoint is slow and fails too often

**Reporter:** on-call (SEV-3 follow-up)
**Priority:** P1

## Context

`GET /teams/{id}/costs` is our slowest endpoint by an order of magnitude. From
last night's page:

- p95 is above 5 seconds for a nine-person team. The dashboard times out at 10s,
  and our largest customer teams are 40+ people.
- The endpoint's error rate tracks the downstream error rate almost exactly. The
  rules service is only ~10% flaky per call, yet whole-team requests fail
  constantly — one bad call takes down the entire response.
- We have no timeouts on downstream calls. If the rules service hangs, we hang.

Nothing downstream is going to get faster: `tax_rules_service` and `fx_service`
are external dependencies at ~150–250ms per call, and that is the budget we have
to work with.

## Ask

Bring p95 for a nine-person team down to **under 1 second** and make a single
flaky downstream call stop failing the whole request, without changing the
response contract or the numbers.

`scripts/measure_latency.py` prints p50/p95 and error rate. **Measure before you
change anything**, and tell me what the numbers say before you tell me what you
plan to do. Flakiness and latency are reproducible via the `FLAKY_RATE` and
`SEED` environment variables.

Note which trade-offs you are making and what you would want to see in
production to know it worked.
