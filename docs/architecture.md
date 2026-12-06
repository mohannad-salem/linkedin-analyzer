# Architecture

Keep this to 1 or 2 pages. Test: if two workers read this and built separate features, would their work fit together?

## Stack

| Part | Choice | Why |
| --- | --- | --- |
| Language and framework | Python 3.13, Django 5.2 LTS (D-028, D-033) | Built-in login and admin area; Mohannad reads Python best |
| Screens | Django templates, htmx, plain CSS, no build step (D-033) | Simple; htmx handles the "working on it" page |
| Database | Postgres (Render managed; Docker locally) (D-029, D-033) | Also holds the job queue |
| Background jobs | django-q2 worker using Postgres; also runs scheduled jobs (D-029) | Slow AI calls don't block the site; restarts don't lose work |
| Sign-in | django-allauth: email code, allowed list; admin needs an authenticator step (D-031) | No passwords to leak |
| AI | Anthropic Python SDK, Claude Sonnet 5.5 for every step, model pinned in settings (D-032) | One model keeps drift tests simple |
| PDF text | pypdf (D-033) | The same text feeds the AI and the quote checks |
| Email | Resend (D-045); printed to the terminal in development (D-033) | Sign-in codes and warnings |
| Settings | One settings module, read with django-environ; mode set by `DJANGO_ENV` (D-043, D-044) | A missing or wrong mode can only make the app stricter |
| Contributor PDFs | Stored in Postgres (D-046) | The web service and worker don't share a disk |
| Hosting | Render, Ohio: web service, worker, Postgres (D-029) | Least upkeep for one person |
| Packages and checks | uv, pytest with pytest-django, ruff, mypy with django-stubs (D-033) | |

## Main pieces and how they connect

```
Browser ──> Web service (Django: pages, admin area, sign-in)
               │   queues jobs, reads results
               v
           Postgres  <── role data files in the repo, loaded by a command (D-034)
               ^
               │   takes jobs, writes results
           Worker (django-q2) ──> Anthropic API (AI steps)
               └─ scheduled jobs (inactivity warnings and deletion, request clean-up)
```

The app is split into Django apps, each owning its own tables:
- **accounts:** sign-in, the allowed list, access requests (D-013, D-031).
- **roles:** loads role data files (roles, lines, stages, rubrics, lists, thresholds) and shows them read-only (D-034).
- **bank:** contributors, consent versions, reference records, review, withdrawal, counts and patterns (D-017 to D-021, D-026, D-027). All its screens live inside the Django admin, behind the authenticator step (D-047). Consent versions are loaded from `docs/consent/` by a command (D-049).
- **analysis** (milestone 2): user uploads, scoring, results and tips (D-008).
- **ai:** the only place that calls the Anthropic API.

The web service never calls the AI directly. It queues a job, and the worker runs it.

## How scoring works (D-008)

1. **Read:** pypdf extracts the text from the uploaded PDF, which is then deleted (D-024). The AI turns the text into profile fields (headline, About, jobs with dates and bullets, education, certifications, skills). The raw text is kept for quote checks.
2. **Measured criteria (code):** years of experience, time in each job and gaps, certifications, employers in the target group, degree level and field, and completeness, all computed from the fields using lists in the role's data.
3. **Judged criteria (AI):** each one is graded 1 to 10 against the rubric descriptions (pinned at 1, 4, 7 and 10), several anonymized reference examples and the role's summary pattern. The output is structured: score, exact quote or "not found", and the gap compared with the references.
4. **Check (code):** quotes must appear in the profile text (after evening out spaces, line breaks and hyphens), "not found" must really be absent, and scores must be in range. At most 2 retries, then a clear error.
5. **Combine (code):** criterion scores times the role's weights give the 0 to 100 score. The result shows each criterion's points.
6. **Tips (AI):** written only from the graded gaps.
7. **Reuse:** section-level grades are stored with a fingerprint of their section, and an unchanged section keeps its grade on re-upload. Whole-profile criteria are re-graded whenever anything changed. Re-uploading the same PDF returns the saved result.
8. **Versions:** the model version is pinned. Each result stores the model and rubric version, and scores are only compared when both match.

Rubrics, weights, lists and descriptions are role data, not code (D-007).

**Service lines (D-011):** a role may have lines (Big Four does; FAANG SWE doesn't). Its rubric then has shared criteria plus line criteria, and the role data sets how the two layers are weighted. Line criteria are graded only against that line's references, while shared criteria may use the whole role's bank. The "too thin" check (D-010) runs per line. If only the line is thin, the user gets the shared part of the score and a plain "line-specific scoring isn't available yet" message.

**Stages (D-021):** every reference is tagged entry, 2-5 years or senior. A stage is "on" for a bank when it has 10 approved references (D-020). A user is compared with the next stage they're aiming for, or the closest stage that is on, with a plain label saying so.

**Certifications (D-012):** these are lists in role data, matched with aliases. A certification in progress earns partial credit.

## Rules every feature must follow

- **No real LinkedIn data in the repo** (D-001). Tests use made-up profiles only.
- **Secrets only from environment variables** (D-002).
- **Nothing role-specific in code** (D-007). Role names, lines, stages, rubrics, lists and thresholds come only from role data files (D-034).
- **Business logic lives in plain Python service modules** inside each app, not in views, templates or admin classes. Views and admin actions call services.
- **All AI calls go through the `ai` app,** which reads the model name from settings, asks for structured output and is replaced by a fake in normal tests. Real-AI tests are marked as drift tests and run only on demand (D-009).
- **Slow work runs on the worker** (D-029). A job that fails or runs past 5 minutes ends in a clear error the person can retry (D-030). How (D-051): each job records `queued_at`; reading its status marks it failed once 5 minutes have passed; django-q2 also stops it at 5 minutes; django-q2 never re-runs a job by itself; retry is a click that queues a new job; a job saves its result only if it is still "running".
- **The product name** comes only from the `PRODUCT_NAME` setting ("Profile Benchmark" for now) (D-048).
- **Personal data is kept to the minimum** the decisions allow. Uploaded PDFs are deleted at the point the decisions say (D-017, D-024). Reference records never hold identity (D-018), and contributor identities are admin-only (D-019).
- **Pages a stranger can reach** show the placeholder name and are set to "noindex" (D-015).

## Environments

`DJANGO_ENV` picks the mode (D-043). Missing or unknown means production.

- **Local (`development`, set in `.env`):** each worker runs the app on their machine with Postgres in Docker, emails printed to the terminal, and a fake AI unless a drift test is being run on purpose.
- **CI (`test`):** set by the CI workflow.
- **Production (`production`, set explicitly on Render; anything unknown is treated the same):** Render, Ohio (D-029). Debug off; the app refuses to start if a required variable is missing. Secrets are set only in Render's settings by Mohannad. Every deploy runs `migrate`, `load_role_data` and `load_consent_versions` before the new version starts (D-049). Database backups keep deleted data for up to 7 days (D-046).
- **How a change gets to production:** Render deploys automatically from `main`. So production changes only when Mohannad merges a milestone into main (D-000, D-037).
