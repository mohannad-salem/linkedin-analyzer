# Project guide for Claude

Read this first in every session. It is the single source of truth for how work happens here.

## The project

- Product brief: docs/brief.md
- Architecture: docs/architecture.md
- Data model: docs/data-model.md
- Decisions log: docs/decisions.md (read it before making any design choice; if your question is answered there, follow it). Its "Rules in force" list is what applies; open docs/decisions-archive/ only when you need an old decision's reasoning.
- How the workflow runs: workflow/README.md

## Stack

Details and reasons: docs/architecture.md and decisions D-028 to D-034 and D-043 to D-051.

- Python 3.13, Django 5.2 LTS, managed with uv.
- Postgres (Render managed in production; Docker locally).
- django-q2 worker on Postgres for slow AI jobs and scheduled jobs.
- django-allauth: sign-in by email code, allowed list, authenticator step for admin.
- Django templates, htmx and plain CSS, with no frontend build step.
- Anthropic Python SDK, with Claude Sonnet 5.5 for every AI step; the model name comes from settings.
- pypdf for PDF text.
- Settings: one settings module, read with django-environ (also parses `DATABASE_URL`); `DJANGO_ENV` picks the mode (D-043, D-044).
- Email: Resend, printed to the terminal in development (D-045).
- Hosting: Render, Ohio (web service, worker, Postgres).

## Commands

These are the intended commands. Milestone 1 creates the files they rely on (`pyproject.toml`, `docker-compose.yml`, the role-data loader).

- Install: `uv sync`
- Start the local database: `docker compose up -d db`
- Set up the database: `uv run python manage.py migrate`, then `uv run python manage.py load_role_data`, then `uv run python manage.py load_consent_versions` (the same three run on every deploy, D-049)
- Run locally: `uv run python manage.py runserver` (site) and `uv run python manage.py qcluster` (worker, in a second terminal)
- Test: `uv run pytest` (never calls the real AI)
- Drift tests (real AI, cost money, on demand only, need `ANTHROPIC_API_KEY`): `uv run pytest -m drift`
- Type check: `uv run mypy .`
- Lint: `uv run ruff check .` and `uv run ruff format --check .`

## Conventions

- **Django apps:** `accounts` (sign-in, allowed list, access requests), `roles` (role data loading, read-only admin), `bank` (contributors, consent, reference records, review, withdrawal, counts), `analysis` (milestone 2: user uploads, scoring, results, tips), and `ai` (the only code that calls the Anthropic API). Each app owns its own tables.
- **Business logic** goes in `services.py` modules inside each app. Views, templates and admin classes stay thin and call services.
- **AI calls** only go through the `ai` app. It reads the pinned model name from settings, asks for structured output, and is replaced by a fake in normal tests. Real-AI tests carry the `drift` marker.
- **Role data** (roles, lines, stages, rubrics, lists, thresholds) lives only in files under `role_data/` and is loaded with `load_role_data`. It is read-only in the admin area and changes only through pull requests (D-034). Never hard-code a role, line or stage name in code (D-007). Files are TOML (D-038), read with Python's built-in `tomllib`.
- **Consent message versions** are written in `docs/consent/contributor-consent-v<N>.md` and loaded with `load_consent_versions`. The admin shows them read-only. A version anyone has agreed to never changes; changes become a new version (D-019, D-049).
- **Settings mode:** `DJANGO_ENV` is `development` (local `.env`), `test` (CI) or `production`. Missing or unknown means production, which is strict (D-043).
- **Contributor PDFs** are stored in Postgres, never on disk (D-046).
- **Admin screens:** intake, review, approve, reject, withdrawal and counts live inside the Django admin (D-047).
- **Cleaned profiles** are one JSON field with a fixed shape checked in code (D-050; shape in docs/data-model.md).
- **The product name** comes only from the `PRODUCT_NAME` setting ("Profile Benchmark" for now) (D-048).
- **Real data never enters the repo** (D-001). No real profiles, PDFs, exports, screenshots or contributor details. Test profiles and PDFs are made up, live under `tests/fixtures/fake/`, and say so. `.env`, uploaded files and local data folders are git-ignored.
- **Environment variables** (never commit values): `DJANGO_ENV`, `DJANGO_SECRET_KEY`, `DATABASE_URL`, `ANTHROPIC_API_KEY`, `ANTHROPIC_MODEL`, `RESEND_API_KEY`, `ALLOWED_HOSTS`. Locally they go in a git-ignored `.env`.
- **Pages a stranger can reach** (sign-in, request access) use the placeholder name, never "LinkedIn Analyzer", and are set to "noindex" (D-015).
- **Slow work** (AI calls, PDF reading) runs as a worker job, never inside a web request (D-029). Jobs that fail or pass 5 minutes end in a clear, retryable error (D-030), enforced as in D-051: checked on every status read, django-q2 timeout as a backstop, no automatic re-runs.
- **Times** are stored in UTC.

- Secrets (keys, tokens, passwords) never go in the repo, a pull request or a chat. Keep them in environment variables or a git-ignored file.
- Every change ships with tests for its acceptance criteria.
- If a command in this file can't run in your environment (for example the database tests need Docker), say so in the pull request instead of skipping it silently.
- Keep pull requests small: one GitHub issue per pull request.

## Branches

- `main` is Mohannad's. Never push to it, never merge into it, never open a pull request that targets it. Only Mohannad merges a milestone into main.
- Each milestone has a branch named `milestone/<slug>`. Feature branches come off it and pull requests target it.
- Never force push. Never rewrite history on a shared branch.
- Never add or remove the `reviewer-approved` or `changes-requested` labels; only the reviewer sets them. Open pull requests as normal pull requests, not drafts.

## When something is not covered

If a design choice is not answered by the docs or the decisions log, do not guess. Stop, describe the question and 2 or 3 options in the pull request or issue, and add the `needs-decision` label. Mohannad answers, and the design partner records the answer in docs/decisions.md.

## Commits

Write clear commit messages describing what changed and why. Do not add co-author or "generated with" lines.
