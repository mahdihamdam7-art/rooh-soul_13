# Project conventions

- Treat this repository as the Heirat Rooh podcast production system. The human user is the sole narrator; every script is written for the user's own recording. Never generate or imply an AI narrator.
- Python support is ">=3.10,<3.14". Use the current CrewAI CLI and current official docs; do not rely on stale API assumptions. The current docs index is https://docs.crewai.com/llms.txt.
- Required flow inputs have no default and include a Pydantic `description`. Optional inputs have a default and a `description`. Internal working state fields have defaults and no descriptions. Keep test values in a `TEST_INPUTS` dict, never as input defaults.
- Crews perform agentic reasoning and content work. Flow methods perform deterministic validation, calculations, routing, and side effects. Arithmetic and rules that must always hold belong in code, not only in prompts.
- Never invent research sources, URLs, DOIs, quotations, statistics, or study names. Clearly separate supported facts, hypotheses, uncertainty, and philosophical interpretation.
- No external write, publication, deletion, account connection, paid service, or deployment unless the user explicitly authorizes that specific action. This first flow is draft-only and has no external writes.
- If a future step writes to an external system, return the created/updated IDs and raise if any required ID is missing. Restrict all test writes to explicitly approved test targets.
- Keep secrets only in local `.env`; list every variable in `.env.example`. Never commit `.env` or request secrets in chat. Set `MODEL` explicitly; every LLM must have a request timeout.
- Use AMP integrations through `apps:` and exact action names from the live AMP listing. Do not invent action names or replace AMP integrations with custom API clients. Prove each connection with a read-only call before any write.
- Do not cache tools whose answers can change. Use a `converter_cls` for every task with `output_pydantic`; the converter must repair malformed JSON rather than raising immediately.
- After each behavior change, run `crewai run`, then `crewai eval`; inspect the trace and confirm that agents actually used their tools. Fix the brief's findings without loosening evaluation criteria.
- Before AMP deployment: local run passes, `uv.lock` is committed, and `crewai deploy validate` passes. Confirm the target organization and deployment details with the user before the first `crewai deploy create`.

# Working in this project

## Current status

The first Flow is a local, draft-only script-production pipeline. It currently uses no AMP app integrations because the live organization action listing has not yet been inspected. It does not publish, email, upload, or write to any external service.

## Commands

```bash
uv tool install crewai
npx skills add crewaiinc/skills
crewai install
crewai run
crewai eval
crewai login
crewai deploy validate
crewai deploy create
```

Read the official generated CrewAI project guidance and current docs before changing framework APIs. Keep `.env` private and use `.env.example` as the complete variable inventory.
