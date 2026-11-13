# PEBL-4431 (stretch) — Expose team cost as an agent tool

**Reporter:** AI Platform
**Priority:** P3

Our support assistant needs to answer "what does the Platform team cost us per
year in USD?" without a human opening the dashboard.

Expose the team-cost lookup as a tool an LLM can call:

- A JSON schema for the tool: name, description, and parameters (team id, and
  the optional reporting currency), written so a model picks it correctly and
  fills it in without guessing.
- A handler that validates the arguments and returns a **structured** result the
  model can read back to the user.
- Failures are part of the contract: unknown team, unsupported currency, and a
  downstream outage must each come back as a structured, distinguishable error
  the model can explain or retry — never a stack trace and never a bare 500.

Keep it in-process (no model call required). Say how you would test that a model
actually uses it correctly.
