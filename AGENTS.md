# AGENTS.md

## Goal
Build and refine this take-home project with a strong backend focus.
Prioritize correctness, clean architecture, clear API contracts, and minimal, practical implementation.

## General Rules
- Follow the existing project structure and naming.
- Keep changes minimal and scoped to the requested task.
- Do not perform broad refactors unless explicitly requested.
- Preserve existing behavior unless the task is to change it.
- Prefer simple, readable solutions over clever ones.
- Make the project submission-friendly: clear, stable, and easy to run.

## Architecture
- Keep strict separation of concerns:
  - `api/` = HTTP layer only
  - `services/` = business logic / orchestration
  - `domain/` = core models and validation
  - `infrastructure/` = DB, LLM, Celery, executors, external integrations
  - `parsers/` = CSV parsing only
- Do not place business logic in routes.
- Do not couple routes directly to DB details.
- Keep LLM access behind an abstraction layer.
- Keep executors modular and pluggable.

## Backend Priorities
When making decisions, prioritize in this order:
1. Correctness
2. API clarity
3. Non-blocking async flow
4. Error handling
5. Clean code
6. Frontend polish

## API Rules
- Use proper HTTP status codes.
- Use consistent JSON responses.
- Error responses should follow:
  - `{ "error": "...", "details": ... }`
- Async endpoints should return:
  - `202 Accepted`
  - `job_id`
- Do not return misleading success codes for error states.

## Async / Jobs
- Long-running work must not block HTTP requests.
- Use Celery for async processing.
- Job-based flows should expose status endpoints.
- Persist results needed after request completion.
- Prefer polling-friendly job contracts.

## CSV / Data Handling
- Parse CSV defensively.
- Handle malformed files gracefully.
- Validate rows before persistence.
- Reject or report invalid values such as:
  - `NaN`
  - empty required fields
  - invalid currency/date/amount
- Prevent invalid JSON responses at all times.

## Executors
- Executors must contain real business logic, not placeholder responses.
- Keep each executor isolated and easy to extend.
- New executors should be added with minimal impact on other code.

## LLM Integration
- Keep provider access abstracted.
- Add retry/fallback behavior for failures.
- Never let LLM failures break the whole pipeline.
- Use safe fallback categorization when needed.

## Testing
- Add focused tests for the requested behavior.
- Prefer meaningful unit/integration tests over placeholder tests.
- Test critical backend flows first:
  - upload
  - validation
  - async jobs
  - executors
  - error responses
- Do not add unnecessary test complexity.

## Docker / Runability
- Keep Docker setup simple and reproducible.
- Ensure the project can be started with:
  - `docker compose up --build`
- Avoid environment-specific assumptions.
- Prefer sensible defaults and clear `.env.example`.

## Documentation
- Keep README concise and practical.
- Document:
  - how to run
  - main endpoints
  - async flow
  - important trade-offs / limitations
- Keep Swagger/OpenAPI in sync with actual behavior.

## Style
- Write clear, professional English in code comments, docs, and prompts.
- Keep functions small and purposeful.
- Avoid overengineering.
- Prefer explicit logic over magic abstractions.

## When Asked To Change Something
- First understand the exact requested scope.
- Change only what is necessary.
- Mention risks or gaps if they materially affect the solution.
- If something is only partially implemented, state it clearly.