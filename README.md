# Heirat Rooh — CrewAI Podcast Flow

A Persian-language, multi-agent production flow for the **Heirat Rooh** podcast. The human host is the only narrator; the system prepares scripts for the host to record.

## Current status

- [x] Initial CrewAI Flow scaffold committed.
- [x] Four distinct agents: research analyst, scriptwriter, independent critic, and final editor.
- [x] Deterministic host/source guardrails and calculated runtime estimate.
- [x] Required/optional input schema and isolated `TEST_INPUTS`.
- [x] `AGENTS.md`, `CLAUDE.md`, `.env.example`, and initial evaluation criteria.
- [ ] Dependency installation and `uv.lock` generation.
- [ ] First local run and `crewai eval`.
- [ ] AMP login, live integrations discovery, and read-only integration proofs.
- [ ] AMP deployment and deployed kickoff verification.

The GitHub-connected environment can commit source files, but it does not provide a project shell/terminal in this session. Therefore no local install, run, eval, login, or deployment is claimed as completed.

## Flow inputs

| Input | Required | Default | Description |
|---|---:|---|---|
| `topic` | Yes | — | Episode topic/question. |
| `source_material` | No | Empty string | User-provided links, citations, and research notes. Without it, the final script receives a source-verification warning. |
| `duration_minutes` | No | 12 | Target duration; validated in code from 3 to 60 minutes. |
| `audience` | No | Persian-speaking curious listener | Intended audience. |
| `creative_angle` | No | Empty string | Optional central angle or question. |

Test values are kept only in `TEST_INPUTS` in `src/heirat_rooh/main.py`; they are not input defaults.

## Agents and handoffs

1. **Research Analyst** — separates supplied evidence, hypotheses, uncertainty, and philosophical interpretation. It must not invent sources.
2. **Scriptwriter** — writes a complete Persian spoken-word script for the human host.
3. **Critical Reviewer** — challenges factual claims, reasoning, and narrative weaknesses.
4. **Final Editor** — applies the critique and prepares the recording draft.

The Flow validates inputs and enforces deterministic rules. The Crew performs the agentic work. The first version has no external writes and never publishes.

## Model configuration

Set `MODEL` explicitly. Every agent receives the same configured CrewAI `LLM` instance with a request timeout.

**Zero-cost starting configuration:** `openrouter/openrouter/free` with `OPENROUTER_API_KEY`. OpenRouter's free router selects an available free model dynamically. This avoids paid inference, but does not guarantee one fixed model or the quality of a top paid model. Free-model capacity and daily limits apply.

For stronger quality later, we can pin a specific free model after evaluating the currently available catalog, or switch to a paid model only with your approval. Never put keys in chat or commit `.env`.

## Integrations

No AMP app integration is enabled yet. After AMP login, inspect the organization's live integration/action listing, select only the apps and exact actions needed, and prove each connection with a read-only call. Do not guess action names. External test writes remain disabled until the user approves explicit test destinations.

## Setup and run

Requires Python `>=3.10,<3.14`.

```bash
# Install uv if missing (macOS/Linux)
curl -LsSf https://astral.sh/uv/install.sh | sh

uv tool install crewai
npx skills add crewaiinc/skills

# From the repository root
cp .env.example .env
# Edit .env: set MODEL and the matching provider API key.
crewai install

# First local test
crewai run
crewai eval
```

Do not commit `.env`. `.env.example` lists all expected environment variables. `uv.lock` must be generated and committed after `crewai install` before deployment.

## Evaluation

Evaluation criteria are in `eval.jsonc`. After every behavior change:

1. Run `crewai run` with `CREWAI_TRACING_ENABLED=true`.
2. Run `crewai eval`.
3. Inspect the trace to verify agent handoffs and any tool use.
4. Apply the evaluation brief's fixes and repeat; never loosen criteria merely to pass.

## Free-tier boundaries

CrewAI currently advertises a Basic Free plan with 50 workflow executions per month. OpenRouter Free currently advertises access to free models and 50 API requests per day; availability, per-model capacity, and limits can change. These are separate services and quotas. No paid model inference or paid CrewAI plan is required for the initial test path, but free service limits are not unlimited.

## AMP login and deployment

Once the project shell is available:

```bash
crewai login
crewai org list
crewai deploy validate
crewai deploy create
crewai deploy status
crewai deploy logs
```

The user must confirm the one-time login code in the browser. Before deployment, confirm the active organization, ensure `uv.lock` is committed, and validate. A deployment uploads `.env` values to AMP, so review its contents before deployment. After deployment, trigger a test run with `TEST_INPUTS`, poll its status, inspect the result, and verify all side effects (none are expected in this first version).

## Decisions still needed

- Confirm model provider/model and add the chosen API key to local `.env`.
- After AMP login, choose which connected apps/actions the flow should use.
- If future test writes are needed, specify an isolated test destination for each app.

## Extend the flow

Add agentic work as Crew tasks; keep deterministic checks, arithmetic, routing, and external side effects in Flow methods or code. For every external write, return and validate the created record ID. Any task using `output_pydantic` must include a JSON-repairing `converter_cls`. Do not cache live or mutating tools.
