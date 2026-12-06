# Decisions log

Every agent reads this before making a design choice. Only the design partner edits this file, and only to record a decision Mohannad made.

It stays short on purpose, because every thread and every review reads it:
- **Rules in force:** one line per decision that still applies, newest first. This is what to follow.
- **Full entries for the current milestone:** the question, options and reasoning for decisions made since the last milestone was merged.

When a milestone is finished, the design partner's "milestone close" session moves its full entries to `docs/decisions-archive/<slug>.md` and keeps their one-line rules here. D-numbers never change. Open an archive file only when you need an old decision's reasoning or the options that were turned down.

## Rules in force

- D-051: A draft job (and later an analysis) counts as failed if it isn't done 5 minutes after it was queued: this is checked whenever its status is read, django-q2 also stops it at 5 minutes, jobs never retry on their own, and a late result is thrown away. (current)
- D-050: A reference record's cleaned profile is one JSON field with a fixed shape checked in code (the same shape the AI returns); role, line, stage and status are normal columns. (current)
- D-049: Consent versions are loaded from `docs/consent/contributor-consent-v<N>.md` by `load_consent_versions` (whole file text plus a fingerprint), run locally and on every deploy; a version anyone agreed to can't change, and the admin shows versions read-only. (current)
- D-048: The product's display name is one setting, `PRODUCT_NAME`, set to the placeholder "Profile Benchmark" until the real name is chosen. Fills in D-015's placeholder. (current)
- D-047: Contributor intake, review (edit, approve, reject), withdrawal and counts all happen inside the Django admin, behind the authenticator step; no separate staff pages. (current)
- D-046: Contributor PDFs are stored inside Postgres, so the web service and worker share them; deleted data stays in Render's database backups until they expire (up to 7 days), and consent version 1 says so. (current)
- D-045: The email service is Resend. Replaces the open "Postmark or Resend" choice in D-033. (current)
- D-044: There is one settings module, which reads environment variables with django-environ (including `DATABASE_URL`). (current)
- D-043: `DJANGO_ENV` sets the mode: `development` (local `.env`), `test` (CI), `production` (set explicitly on Render), and anything missing or unknown also means strict production. (current)
- D-042: The consent message says the tool is invite-only for now and may later open to the public or become a paid product, with cleaned profiles still used as reference examples; before that happens, Mohannad messages every active contributor and gives them at least 30 days to withdraw. (current)
- D-041: The contact address in outreach and the consent message is an address on the neutral placeholder domain, never Mohannad's personal email; the repo only ever holds a placeholder for it. (current)
- D-040: Version one success measure: 10 approved entry references for FAANG SWE within 2 months of milestone 1 shipping, and Mohannad's own score breakdown feels right to him in milestone 2. (current)
- D-039: Sign-in allows 5 wrong code tries before a new code is needed; contributor PDF uploads are limited to 5 MB. (current)
- D-038: Role data files are TOML. (current)
- D-037: Render deploys production automatically from `main`, so production changes only when Mohannad merges a milestone. (current)
- D-036: Rejecting a contributor's draft permanently deletes the PDF and the draft, and marks the contributor "not used" with the date. (current)
- D-035: Milestone 1 is "reference bank intake" (the admin side, so outreach can start); milestone 2 is "score my own profile" (an admin-only scoring preview). The consent message text, with a version number, is written as part of milestone 1's docs. (current)
- D-034: Role data (rubrics, weights, descriptions, lists, stage rules, thresholds) lives only in files in the repo; it is loaded into the database, the admin area shows it read-only, and it changes only through pull requests. (current)
- D-033: Tools: Python 3.13, Django 5.2 LTS, uv, pytest with pytest-django (AI replaced by fakes in normal tests; real-AI drift tests run separately), ruff, mypy with django-stubs, Django templates with htmx and plain CSS, django-q2 on Postgres, pypdf, the anthropic SDK, a transactional email service (Resend, set by D-045) with emails printed to the terminal in development, Postgres in Docker locally. django-environ added by D-044. (current)
- D-032: One mid-tier model (Claude Sonnet 5.5) does every AI step (reading, grading, tips, drafting reference records); model names are settings with the version pinned, revisited once drift tests give numbers. (current)
- D-031: Users sign in with a 6-digit code sent by email (django-allauth); only allowed-list emails get a code; codes expire after 10 minutes and wrong tries are limited. The admin account also needs an authenticator-app second step, with recovery codes Mohannad keeps in his password manager. (current)
- D-030: An analysis that fails or isn't finished after 5 minutes shows the user a clear error with a "try again" option, and doesn't count toward their monthly limit (D-014). (current)
- D-029: Hosting is Render, Ohio region: a web service, a background worker and a managed Postgres database. Analyses run on the worker from a job queue stored in Postgres (no Redis); the web page shows "working on it" and checks back. Scheduled jobs run on the same worker. Rough hosting cost about $20 to $22 a month. (current)
- D-028: The stack is Python with Django and Postgres, running on one small always-on server; Django's built-in login and admin area are used for access, the allowed list, requests, contributors and record review. (current)
- D-027: Proof of consent is stored in the app: the contributor list keeps the date, the channel and a short exact quote of the person's agreement, so the original conversation can be deleted. Changes D-019's "where the yes lives". (current)
- D-026: No "contribute your profile" page in version one (a later milestone may add one, still with Mohannad's approval of each record). In version one, contributors send their PDF by email or LinkedIn message; Mohannad uploads it in the admin area, logs consent (D-019), then deletes it from his email or LinkedIn messages and his downloads, so the app is the only copy until it's deleted after approval. (current)
- D-025: Privacy notices: a notice and consent tick at upload (what's kept, that data is stored in the US (D-029), that the profile goes to an AI provider, Anthropic, processing in the US by default, the 12-month inactivity deletion, and how to delete everything); a short notice on the request-access form (what's collected, why, turned-down requests deleted after 30 days, how to ask for deletion); and a rate limit on the request form. (current)
- D-024: A user's uploaded PDF is deleted right after it is read; the app keeps only the profile text, extracted fields, section fingerprints and results. Users can delete all their data with one button, and accounts inactive for 12 months are deleted with all their data, after a warning email about 2 weeks before. (current)
- D-023: The app suggests the user's current stage from their profile, and the user confirms or changes it before the analysis runs. (current)
- D-022: Big Four references must be Canada-based; FAANG software engineer references can be based anywhere. (current)
- D-021: Every reference is tagged with a stage (entry, 2-5 years, senior), and each stage's definition of "strong" (got in and progressed on time) is role data. Each stage switches on by itself at 10 approved references (D-020); version one needs only the entry stage. Users are compared with the next stage they're aiming for, or the closest stage that is on, with a plain label saying so. Strong senior contributors can be accepted now; their records wait until their stage fills. (current)
- D-020: A bank needs 10 approved references to show a score (the Big Four shared criteria need 10 across both lines); results between 10 and 19 carry an "early results, based on N reference profiles" label; from 20 the label goes. Only approved references count, and a bank that drops below 10 goes back to showing no score. Counts are per bank and per stage (D-021). Thresholds are settings, not code. (current)
- D-019: Proof of consent lives in a private, admin-only contributor list inside the app, kept apart from the bank: date, consent message version (the versions' text is stored), channel and a short quote of their agreement (D-027 replaced "where the yes lives"), and the record ID. Withdrawal is one action that deletes the record and recalculates patterns, leaving only name, "withdrawn" and the date. (current)
- D-018: Contributors can withdraw at any time: their record is deleted and the patterns are recalculated. The contributor-to-record link is kept privately, apart from the bank. The consent message says what is kept, what is removed, that the original PDF is deleted after approval, that both the original profile and the cleaned version are processed by an AI service, and that after withdrawal only their name, "withdrawn" and the date are kept so they are never contacted again. (current)
- D-017: Reference records keep everything that shows quality (titles, firm, school, city, numbers in bullets, real wording, skills, certifications, years at each level) and remove what identifies the person (name, photo, contact details, profile URL, client names, internal product names, exact dates, anything Mohannad judges identifying). The AI drafts each record; Mohannad approves or fixes it before it enters the bank. The original PDF is deleted after approval, and reference text is never shown to users word for word. (current)
- D-016: User referral invites are out of scope for version one; a later milestone may add them. (current)
- D-015: Pages a stranger could reach (request access, sign-in) show a neutral placeholder name ("Profile Benchmark", set by D-048), with no "LinkedIn" in the name, logo or web address, and ask search engines not to list them ("noindex"). (current)
- D-014: Two cost guards: a monthly spending limit set in the Anthropic console, and a per-user cap of about 10 analyses a month. Cost plans assume paid API usage; Max-plan credits are not counted until Mohannad has checked his billing. (current)
- D-013: Access is invite-only through an allowed list of emails Mohannad manages, plus an unlisted "request access" link he shares only in outreach and with friends; requests wait in a list until he approves them, and approved emails join the allowed list. Expected size: Mohannad alone at launch, about 100 users after release. Replaces D-003. (current)
- D-012: Canada is the main market; certification lists start Canadian-first (CPA Canada and its path, legacy CA/CMA/CGA) alongside ACCA, ACA, US CPA and technology certifications such as CISA; a certification in progress earns partial credit. (current)
- D-011: The Big Four role is broad with two layers: shared criteria for every Big Four profile plus criteria and certifications for the service line the user picks; references and the "too thin" check are tracked per line. Version one ships two lines: audit, and technology and risk. (current)
- D-010: When a role's reference bank is too thin to trust, the app tells the user so instead of showing a confident score (the "too thin" threshold is set with the reference bank decisions). (current)
- D-009: AI drift tests on made-up profiles: repeat (5 runs, each judged criterion within a 2-point spread, total within 5 points), anchor (within 1 point of 1/4/7/10), one-edit (other sections' grades unchanged) and range (total inside expected range). (current)
- D-008: Scoring uses a per-role rubric stored as data; "measured" criteria are computed by code, "judged" criteria are graded 1 to 10 by an AI with verified quotes; code combines them into the 0 to 100 score, and tips are written only from the graded gaps (details in docs/architecture.md, "How scoring works"). (current)
- D-007: Version one covers two target roles, Big Four (scope set by D-011) and FAANG software engineer; adding a role must be a data change, not a code change. A public launch with more roles is a possible future step, not part of version one. (current)
- D-006: Users bring their profile in by uploading LinkedIn's "Save to PDF" file; there is no paste-text or data-export path in version one. (current)
- D-005: Reference profiles come only from people who personally agreed to contribute (Mohannad asks them one by one); no scraping, no bought data, no automated messaging. (current)
- D-004: "LinkedIn Analyzer" is an internal working name only; the product gets a real name before anything goes public. (current)
- D-003: Version one is a hosted website with logins; not open to the public. Who gets access is set by D-013, which replaced the "small invited group" part. (current)
- D-002: API keys and other secrets only ever come from environment variables (or a git-ignored local file); never from the repo, a PR, an issue or a chat. (current)
- D-001: The repo is public, so no real LinkedIn data ever goes in it: no profiles, exports, PDFs, CSVs, screenshots or raw reference profiles. Tests use made-up profiles only, and every data folder is git-ignored. (current)
- D-000: Agents build in threads that open pull requests into milestone branches; only Mohannad merges into main. See workflow/README.md. (setup)

## Full entries for the current milestone

Format for each entry, newest first:

```
## D-001: Short title (YYYY-MM-DD)
Question: what was asked, and where it came from (issue or PR number)
Options considered: A, B, C
Decision: what Mohannad chose
Why: his reason, in a sentence or two
Applies to: which parts of the app this rule covers
```

## D-051: How the 5-minute limit is enforced (2026-12-06)
Question: how a draft job that fails or runs too long ends in a clear, retryable error (criterion 20, D-030). Raised as an open question when milestone 1 was planned.
Options considered: A) rely only on django-q2's own task timeout; B) a scheduled clean-up job that marks old jobs failed; C) check the age whenever the status is read, plus django-q2's timeout as a backstop.
Decision: Mohannad left this to the design partner, who picked C:
- Every job records `queued_at`. A job not done 5 minutes after `queued_at` counts as timed out.
- Whenever a job's status is read (the review screen, the "working on it" check-back), code checks this and, if needed, marks the job failed with a plain "took longer than 5 minutes" error and a retry button. This also covers a worker that is down and never picked the job up.
- On the worker, django-q2's task timeout is 5 minutes, so a stuck job is stopped. The Anthropic client has its own request timeout, shorter than that. django-q2's `retry` setting is longer than the timeout, so it never re-runs a job by itself.
- Jobs make one attempt. Retrying is Mohannad's click, which queues a new job with a new `queued_at` (no paying twice for an automatic re-run).
- A job saves its result only if its status is still "running". A job that finishes after being marked failed throws its result away.
Why: works even when the worker is down, needs no extra scheduled job, and never runs AI calls nobody asked for.
Applies to: DraftJob in milestone 1 and, the same way, analyses in milestone 2 (D-030).

## D-050: How a reference record's cleaned fields are stored (2026-12-06)
Question: whether the cleaned profile (headline, About, jobs, education, certifications, skills) is one JSON field or separate tables. Raised as an open question when milestone 1 was planned.
Options considered: A) one JSON field with a fixed shape checked in code; B) separate tables (jobs, schools, certifications, skills); C) normal columns for single values, JSON for the lists.
Decision: Mohannad left this to the design partner, who picked A:
- `ReferenceRecord` keeps role, line, stage, status and approved_at as normal columns, because counts and filters use them.
- The cleaned profile is one JSON field, `cleaned`. Its shape is written once in code (typed classes) and checked on every save. The AI's structured output for a draft uses the same shape.
- The review screen doesn't show raw JSON: it shows each part as normal form fields, with add and remove for jobs, schools, certifications and skills.
- Milestone 2's user profile fields are meant to use the same shape, so reference and user profiles compare like for like (to be confirmed then).
Why: the AI returns this shape anyway, deleting a record is one row, and one shared shape for both sides of the comparison avoids a second translation. The cost is a custom review form instead of Django's ready-made inline tables.
Applies to: ReferenceRecord, the AI draft step, the review screen and the identifying-detail check (criterion 19).

## D-049: How consent versions get into the app (2026-12-06)
Question: how consent message version 1 is stored in the app (criterion 15). Raised as an open question when milestone 1 was planned.
Options considered: A) a management command that reads the files in `docs/consent/`; B) a database migration with the text copied in; C) typed into the admin by hand.
Decision: Mohannad left this to the design partner, who picked A:
- `uv run python manage.py load_consent_versions` (bank app) reads every `docs/consent/contributor-consent-v<N>.md`. The version number comes from the file name. It stores the whole file text unchanged and a fingerprint (SHA-256) of it.
- Running it twice gives the same result. If a stored version's file text has changed: when nobody has agreed to it, the stored text is updated; when anyone has agreed to it, the command stops with an error naming the file and changes nothing (D-019). It never deletes a version.
- It runs locally after `migrate`, and on every deploy before the new version starts, together with `load_role_data` (for example as Render's pre-deploy command).
- The admin shows consent versions read-only: no add, edit or delete (criterion 15).
Why: the docs file stays the single source of the text, like role data (D-034), and changes go through pull requests with history.
Applies to: ConsentVersion, the bank app, the deploy setup and docs/consent/.

## D-048: Product name setting (2026-12-06)
Question: where the product's display name comes from, and the placeholder value. Raised when milestone 1 was planned.
Options considered: Mohannad stated this as a rule.
Decision: the display name is one Django setting, `PRODUCT_NAME`, in the settings module. Its value is "Profile Benchmark" until the real name is chosen (D-004). Every page a stranger can reach, and every email, uses the setting; the name is never typed anywhere else.
Why: changing the name later is a one-line change.
Applies to: the sign-in page, emails, the request-access page later, and D-015 (this is its placeholder name).

## D-047: Review happens in the Django admin (2026-12-06)
Question: whether review and approve/reject live in the Django admin or on separate staff pages. Raised when milestone 1 was planned.
Options considered: Mohannad stated this as a rule.
Decision: contributor intake, upload, the review screen (edit, approve, reject), withdrawal and counts all live inside the Django admin, behind the authenticator step (D-031). Custom review pages are fine as long as they are part of the admin site and protected the same way.
Why: one protected place for everything that touches contributors' identities.
Applies to: the bank app's screens.

## D-046: Contributor PDFs are stored in Postgres (2026-12-06)
Question: where uploaded contributor PDFs are kept, given the web service and the worker on Render don't share a disk. Raised when milestone 1 was planned.
Options considered: Mohannad stated this as a rule.
Decision: the PDF's bytes are stored in a column of `ContributorUpload` in Postgres, not on a disk or a file storage service. Deleting the row deletes the PDF. Pages that list uploads never load the bytes.
Note on backups: Render keeps database backups for 3 days (Hobby workspace) or 7 days (Professional or higher), and a manual export for 7 days. So a deleted PDF, or a cleaned profile deleted after a withdrawal, stays in those backups until they expire. Consent version 1 gets one line saying so ("up to 7 days"); nobody has agreed to version 1 yet, so it can still change (D-019).
Why: one place for the file that both services can reach, with no extra service to set up or secure.
Applies to: ContributorUpload, deletion on approval, rejection and withdrawal, docs/consent/contributor-consent-v1.md, and Mohannad's setup (don't download database exports with real data, or delete them straight after).

## D-045: Email service (2026-12-06)
Question: Postmark or Resend (left open in D-033). Raised when milestone 1 was planned.
Options considered: Postmark; Resend.
Decision: Resend. Its key comes from the `RESEND_API_KEY` environment variable. Development still prints emails to the terminal.
Why: Mohannad's choice.
Applies to: sign-in emails, later warning emails, settings and Mohannad's setup.

## D-044: One settings module, read with django-environ (2026-12-06)
Question: how settings are organised and how environment variables are read. Raised when milestone 1 was planned.
Options considered: one settings module; separate settings files per mode.
Decision: one settings module. It reads environment variables (and the local `.env`) with django-environ, which also turns `DATABASE_URL` into Django's database settings. What differs between modes is decided inside it by `DJANGO_ENV` (D-043).
Why: one file to read, and one small, common library for environment variables.
Applies to: settings and the tool list (D-033).

## D-043: How the app knows it's in production (2026-12-06)
Question: how the app decides whether it's in production, so it can refuse to start with missing secrets (criterion 3). Raised when milestone 1 was planned.
Options considered: Mohannad stated this as a rule.
Decision: a `DJANGO_ENV` variable with three values:
- `development`: set in the local `.env`. Debug on, emails printed to the terminal.
- `test`: set by CI.
- `production`: the strict mode. Debug off, and the app refuses to start if a required variable is missing, naming it without printing any value.
If `DJANGO_ENV` is missing or has any other value, the app treats it as production. Even so, Render sets `DJANGO_ENV=production` explicitly on the web service and the worker (Mohannad, at the readback).
Why: a typo or a forgotten variable can only make the app stricter, never looser.
Applies to: settings, CI, the local `.env` and Render.

## D-042: Contributors are told the tool may go public or paid (2026-12-06)
Question: what contributors are told about the tool's future, since it may not stay invite-only (D-007 lists a public launch as a possible future step). Raised by Mohannad after the readback.
Options considered: Mohannad stated this as a rule.
Decision: the opening message says the tool is "invite-only for now". The consent details include an "If this changes" paragraph: the tool may later open to the public or become a paid product, and the contributor's cleaned profile would keep being used as a reference example. Before that happens, Mohannad messages every active contributor and gives them at least 30 days to withdraw.
Why: contributors agree knowing the tool's possible future, and get a real chance to leave before anything changes.
Applies to: docs/consent/contributor-consent-v1.md, outreach, and any future public or paid launch. Active contributors' contact details must be kept so they can be messaged (D-019 already keeps them until withdrawal).

## D-041: Contact address in outreach (2026-12-06)
Question: which email address the consent message gives for withdrawals and questions. Raised by Mohannad at the readback.
Options considered: Mohannad stated this as a rule.
Decision: the contact address is an address on the neutral placeholder domain (D-015), not Mohannad's personal email. The consent message in the repo keeps a placeholder (`[contact email]`); the real address is filled in only in the messages Mohannad sends.
Why: the repo is public, and a personal address in it would be exposed.
Applies to: docs/consent/, outreach messages and the setup checklist (the domain's email).

## D-040: How we'll know version one works (2026-12-06)
Question: one or two measurable signs of success for the brief. Readback of the first design session.
Options considered: the design partner offered an example; Mohannad took it as written.
Decision: 10 approved entry references for FAANG software engineer within 2 months of milestone 1 shipping, and Mohannad's own score breakdown feels right to him in milestone 2.
Why: the first shows outreach and intake work; the second is the first real check on the scoring idea.
Applies to: the brief.

## D-039: Sign-in tries and upload size (2026-12-06)
Question: two numbers the design partner filled in for milestone 1. Readback of the first design session.
Options considered: the design partner proposed 5 tries and 5 MB; Mohannad accepted.
Decision: after 5 wrong sign-in code tries, the code stops working and a new one must be requested. Contributor PDF uploads are limited to 5 MB.
Why: limits guessing a 6-digit code; LinkedIn "Save to PDF" files are far smaller than 5 MB.
Applies to: sign-in (D-031) and contributor uploads (D-026).

## D-038: Role data file format (2026-12-06)
Question: the file format for role data (D-034). Readback of the first design session.
Options considered: A) TOML; B) YAML.
Decision: A. Role data files are TOML.
Why: Python reads TOML with nothing extra installed, and it handles long multi-line text.
Applies to: `role_data/` and the loader.

## D-037: How changes reach production (2026-12-06)
Question: how a change gets to the live site. Readback of the first design session.
Options considered: the design partner proposed automatic deploys from `main`; Mohannad accepted.
Decision: Render deploys production automatically from `main`. Production changes only when Mohannad merges a milestone into main (D-000).
Why: Mohannad's merge is the single approval step for anything going live.
Applies to: the Render configuration and the workflow.

## D-036: Rejecting a contributor's draft (2026-12-06)
Question: what happens when Mohannad rejects a drafted reference record (for example, the person doesn't fit the stage rules). Readback of the first design session.
Options considered: the design partner proposed full deletion; Mohannad accepted.
Decision: on rejection, the PDF and the draft are permanently deleted, and the contributor entry is marked "not used" with the date.
Why: nothing is kept that won't be used, and the "not used" note avoids asking the same person again by mistake.
Applies to: the review screen and the contributor list.

## D-035: First milestones (2026-12-06)
Question: the smallest first milestone worth building. First design session.
Options considered: A) reference bank intake (admin side only); B) score my own profile (scoring first, against a made-up bank); C) both together.
Decision: A first, then B as milestone 2. Milestone 1 lets Mohannad sign in as admin, record contributors and consent, upload PDFs, review AI-drafted cleaned records, approve them, handle withdrawals and see counts per bank and stage, on the live Render site. The consent message text, with a version number, is drafted as part of milestone 1's docs (docs/consent/), because outreach can't start without it.
Why: under D-026 the app must be the only place a contributor's PDF lives, so outreach (the slowest part, likely months for Big Four) can't start until the admin side exists. Rubrics can be drafted alongside.
Applies to: docs/features/01-reference-bank-intake.md and the order of work.

## D-034: Where role data lives (2026-12-06)
Question: whether role data lives in files in the repo or is edited in the admin area. First design session.
Options considered: A) files in the repo as the source of truth; B) only in the admin area.
Decision: A, strictly. Files in the repo are the only source of truth for role data: rubrics, weights, score descriptions, certification and employer lists, stage rules and thresholds. They are loaded into the database; the admin area shows them read-only; Mohannad changes them only through pull requests. Role data files hold no real profiles (D-001).
Why: the database never drifts from the repo, and every change is reviewed and has history. The rubric text isn't personal data, so a public repo is fine (anyone can read the rubrics).
Applies to: role data files, the loader, the admin area and the rubric version stored with each result (D-008).

## D-033: Tools and libraries (2026-12-06)
Question: the tools and libraries for the Django stack. First design session.
Options considered: the design partner proposed a set; Mohannad accepted it as a set (with role data changed by D-034).
Decision: Python 3.13; Django 5.2 LTS; uv with locked versions; pytest with pytest-django, with AI calls replaced by fakes in normal tests and the real-AI drift tests (D-009) run separately on demand; ruff for lint and format; mypy with django-stubs; Django templates plus htmx with plain CSS and no build step; django-q2 stored in Postgres (D-029); pypdf for PDF text, the same text used for quote checks; the official anthropic Python SDK; a transactional email service (Postmark or Resend; the pick is still open) with its key in an environment variable and emails printed to the terminal in development; Postgres in Docker for local work (if Docker isn't available, the worker says so in the PR).
Why: a small, common, well-documented set that agents and Mohannad can both work with.
Applies to: all code, tests and CLAUDE.md commands.
Updated: the email pick is Resend (D-045); django-environ joins the set (D-044).

## D-032: Which AI model does what (2026-12-06)
Question: which Claude model runs each AI step. First design session.
Options considered: A) one mid-tier model (Sonnet 5.5) for everything; B) Haiku for reading and drafting, Sonnet for grading and tips; C) Opus for grading.
Decision: A. Claude Sonnet 5.5 does every AI step: reading PDFs into fields, grading, tips and drafting reference records. Model names are settings (environment variables) with the version pinned (D-008). Revisit once the drift tests (D-009) give numbers.
Why: one pinned model keeps the drift tests simple; about 10 to 15 US cents per analysis at current prices.
Applies to: every AI call and the settings.

## D-031: How people sign in (2026-12-06)
Question: the sign-in method for users and the admin. First design session.
Options considered: A) email and password; B) a 6-digit code sent by email; C) sign in with Google.
Decision: B, using django-allauth. A user types their email; only emails on the allowed list (D-013) get a code. Codes expire after 10 minutes, and wrong tries are limited. Mohannad's admin account also needs a second step from an authenticator app, with recovery codes he keeps in his password manager.
Why: no passwords to store or leak, and the allowed list fits naturally. The admin area holds contributors' identities and consent records, so it gets the extra step.
Applies to: sign-in, the admin area, and email sending (a proper email-sending service is needed).

## D-030: Failed or slow analyses (2026-12-06)
Question: what the user sees when an analysis fails or takes too long. Set by Mohannad with D-029.
Options considered: Mohannad stated this as a rule.
Decision: if an analysis fails, or isn't finished 5 minutes after it was queued, the user sees a clear error and can try again. A failed or timed-out analysis does not count toward the user's monthly limit (D-014). The Anthropic console spending limit (D-014) still caps the total cost of repeated failures.
Why: users shouldn't lose part of their monthly allowance to the app's own failures.
Applies to: the analysis job, the "working on it" page and the monthly cap count.

## D-029: Hosting and how slow analyses run (2026-12-06)
Question: where the app runs, and how the 20 to 60 second AI calls run there. First design session.
Options considered: hosting: A) Render (US regions); B) DigitalOcean in Toronto; C) a self-managed server. Slow calls: A) inside the web request; B) a background worker with a job queue.
Decision: Render, Ohio region, with three parts:
- a web service (the Django site and admin area);
- a background worker that takes analysis jobs from a queue stored in Postgres (a library such as django-q2; no Redis) and also runs the scheduled jobs (inactivity warnings and deletions, removing turned-down requests);
- a managed Postgres database with backups.
The web app queues each analysis and shows a "working on it" page that checks back every few seconds.
Rough cost: about $7 (web) + $7 (worker) + $6 to $7 (Postgres) = about $20 to $22 a month, plus AI usage (about $30 to $50 a month at about 100 users; close to zero at launch). Prices are to be checked on Render's pricing page before budgeting.
Why: the least upkeep for one person; Canadian storage buys little while the AI runs in the US anyway. A worker keeps the site fast and doesn't lose analyses on restart. Ohio and Virginia are both close to eastern Canada; Ohio was picked.
Applies to: deployment, the analysis flow, scheduled jobs and the privacy notice (data stored in the US).

## D-028: The stack (2026-12-04)
Question: the overall shape of the app: language, framework, database and how it runs. First design session.
Options considered: A) Python with Django plus Postgres on one small server; B) TypeScript with Next.js plus Postgres, hosted on Vercel; C) mostly Supabase with a light frontend.
Decision: A. Python with Django and Postgres, running on one small always-on server. Django's built-in login and admin area are used for the allowed list, access requests, the contributor list, record review and withdrawal. Slow AI calls and scheduled jobs (inactivity warnings and deletion, removing turned-down requests) run on the same setup.
Why: the app is heavy on admin and data, which Django's admin area covers almost for free; Python has strong PDF tools and the main Anthropic SDK; and Python is the language Mohannad reads best.
Applies to: all code. Hosting, tooling and other details are decided separately.

## D-027: Proof of consent stored in the app (2026-12-04)
Question: D-019 proved consent by storing where the "yes" lives, but D-026 has Mohannad delete that email or message because it holds the PDF. First design session.
Options considered: A) delete only the PDF message and keep the "yes" message; B) store the agreement in the app.
Decision: B. The contributor list stores the date, the channel (email or LinkedIn message) and a short exact quote of the person's agreement (for example "Yes, happy to contribute"). The whole conversation can then be deleted. This replaces D-019's "where the yes lives".
Why: proof lives in one protected place and works however people reply; Gmail can't remove just an attachment.
Applies to: the contributor list (D-019) and the admin steps (D-026).

## D-026: How contributions arrive in version one (2026-12-04)
Question: whether a "contribute your profile" page with consent belongs in version one. Raised by Mohannad at the start of the session.
Options considered: A) a contribute page in version one; B) manual in version one, a page in a later milestone; C) always manual.
Decision: B. Version one has no contribute page. The admin steps for each contributor are:
1. The contributor agrees and sends their PDF by email or LinkedIn message.
2. Mohannad uploads the PDF in the admin area and logs their consent in the contributor list (D-019).
3. Mohannad deletes the PDF from his email or LinkedIn messages and from his downloads, so the app is the only place it lives.
4. The AI drafts the cleaned record; Mohannad approves or fixes it; the PDF is deleted on approval (D-017).
A later milestone may add a contribute page; it should still need Mohannad's approval of each record and probably work only through a personal link sent to each person.
Why: Mohannad knows everyone he asked, so the bank stays trustworthy (no fake "KPMG senior" profiles), and manual work is fine for the 30 to 60 contributors version one needs.
Applies to: the admin area and outreach process.

## D-025: Privacy notices and request-form limits (2026-12-04)
Question: what users and people requesting access are told, given Canadian privacy law (PIPEDA, Quebec's Law 25). First design session.
Options considered: the design partner suggested these additions with D-024; Mohannad accepted them and added the inactivity line.
Decision:
- At upload: a privacy notice and a consent tick the user must check. The notice says what is kept (D-024), that data is stored in the US (added after D-029: Render, Ohio), that the profile is sent to an AI provider (Anthropic, which processes in the US by default), that accounts inactive for 12 months are deleted with all their data, and how to delete everything.
- On the request-access form: a short notice saying what is collected (name, email), why, that turned-down requests are deleted after 30 days, and how to ask for deletion.
- The request-access form has a simple rate limit against spam.
Why: users and requesters should know what happens to their data before they hand it over.
Applies to: the upload screen, the request-access page and request handling.

## D-024: What the app keeps from a user's upload (2026-12-04)
Question: what the app stores from a user's own upload, and for how long. First design session.
Options considered: A) delete the PDF right after reading, keep text, fields and results; B) keep the PDF too; C) keep nothing (ruled out because it breaks D-008).
Decision: A. The uploaded PDF is deleted right after it is read. The app keeps only what D-008 needs: the profile text (for quote checks), the extracted fields, section fingerprints and saved results. A "Delete my data" button removes the account, profile text and all results. Accounts inactive for 12 months are deleted with all their data (Mohannad's addition). A warning email goes out about 2 weeks before the deletion (added with D-026's discussion).
Why: keep exactly what the scoring needs and nothing more; a leak can't expose files that don't exist.
Applies to: upload handling, storage, account settings, and a scheduled clean-up job.

## D-023: How the app knows a user's stage (2026-12-04)
Question: how the app decides a user's current stage, so it can compare them with the next stage (D-021). First design session.
Options considered: A) worked out from the profile; B) the user picks; C) the app suggests and the user confirms.
Decision: C. The app suggests the current stage from the profile (for example, years since the first full-time job) and shows it with the stage they'll be compared with. The user confirms or changes it before the analysis runs.
Why: right most of the time with one click, and easy to fix when internships, part-time work or a career change confuse the dates.
Applies to: the upload and analysis flow, and the results screen labels.

## D-022: Where references must be based (2026-12-04)
Question: whether references must be based in Canada. First design session (reference bank).
Options considered: the design partner suggested Canada-based for Big Four and anywhere for FAANG; Mohannad agreed.
Decision: Big Four references (both lines) must be Canada-based. FAANG software engineer references can be based anywhere. The rule is role data.
Why: Big Four practices, designations and promotion paths differ by country, and the main market is Canada (D-012); FAANG software engineering is much the same everywhere.
Applies to: who Mohannad asks, the review step (D-017) and role data.

## D-021: Who counts as "high end": stages (2026-12-04)
Question: which people the reference banks should hold, given most users are students or early-career. First design session (reference bank).
Options considered: A) anyone at the target firms; B) strong recent entrants (got in within ~4 years and progressed on time); C) stage-matched (entry, 2-5 years, senior), users compared with their next stage.
Decision: a mix of B and C.
- Every reference is tagged with a stage: entry, 2-5 years or senior.
- Each stage uses B's idea of strong: got into the target job and progressed on time. Each stage's rule is stored as role data (for example, for FAANG SWE entry: joined as a software engineer at a listed company at entry level or one above; for Big Four entry: joined the line's practice and promoted on schedule, CPA earned or in progress).
- Version one only needs the entry stage at 10 approved references. Other stages switch on by themselves when they reach 10 approved references (D-020); no code change or release is needed.
- Users are compared with the next stage they're aiming for. If that stage isn't on yet, they're compared with the closest stage that is, with a plain label saying so.
- Strong senior contributors can be accepted now; their records are approved and stored but not used until their stage fills.
Why: users get compared with people one step ahead of them, which gives useful tips; stages fill as outreach grows without any code change.
Applies to: reference records (stage tag), role data (stage rules), thresholds (D-020, now counted per bank and stage), scoring and the results screen labels.

## D-020: How many references before a score counts (2026-12-04)
Question: the "too thin" threshold for D-010. Version one has three banks: FAANG software engineer, Big Four audit, Big Four technology and risk. First design session (reference bank).
Options considered: A) 5 per bank; B) two steps: 10 to show a score, an "early results" label until 20; C) 25 or more per bank.
Decision: B.
- A bank needs 10 approved references before its score is shown at all. The Big Four shared criteria need 10 approved references across both Big Four lines.
- Results based on 10 to 19 references carry the label "early results, based on N reference profiles". From 20 the label goes.
- Only approved references count; pending (not yet reviewed) and withdrawn ones don't.
- If a withdrawal drops a bank below 10, it goes back to showing no score (or, for a Big Four line, only the shared part per D-011) until it is refilled.
- The thresholds (10 and 20) are settings, not code.
- Confirmed with D-021: counts are per bank and per stage. For example, "Big Four audit, entry" needs its own 10, and the Big Four shared criteria need 10 across both lines at the same stage.
Why: honest scores early, with a label that tells users how much to trust them.
Applies to: scoring, the results screen, the thin-bank message (D-010, D-011) and withdrawal (D-019).

## D-019: Proof of consent and what's left after withdrawal (2026-12-04)
Question: what is kept as proof that a contributor agreed, and what remains after they withdraw. First design session (reference bank).
Options considered: A) a private spreadsheet outside the app; B) a private admin-only contributor list inside the app, apart from the bank. After withdrawal: (i) delete everything; (ii) keep only name, "withdrawn" and the date.
Decision: B with (ii). The app holds an admin-only contributor list, separate from the reference bank. Each entry stores: name and contact, the date of consent, which consent message version they saw (the text of every version is stored), where the "yes" lives (for example "email of <date>" or "LinkedIn message"), not a copy of the conversation, and the ID of their reference record. (Changed by D-027: instead of where the "yes" lives, the entry stores the channel and a short exact quote of the agreement.) Withdrawal is one admin action that deletes the reference record, recalculates the line's patterns and reduces the entry to name, "withdrawn" and the date.
Why: withdrawal can't be half-done, and keeping a minimal note means a withdrawn person is never asked again.
Applies to: the admin area, the contributor list, deletion and pattern recalculation. This data is real personal data and never goes in the repo (D-001).

## D-018: Withdrawal and the consent message (2026-12-04)
Question: how contributors withdraw, and what they are told when asked. First design session (reference bank).
Options considered: Mohannad set these rules as additions to D-017.
Decision:
- Contributors can withdraw at any time. Every reference record can be deleted on its own, and the line's patterns are recalculated after a deletion.
- The link between a contributor (who they are) and their record is kept privately, apart from the bank.
- The consent message tells contributors what is kept (including firm, title, school and city), what is removed, that the original PDF is deleted after approval, that both their original profile and the cleaned version are processed by an AI service (the AI drafts the cleaned record from the original), and that if they withdraw, only their name, "withdrawn" and the date are kept so they are never contacted again.
Why: contributors agree knowingly and can change their mind, and the bank itself never holds who they are.
Applies to: outreach wording, the contributor records, deletion, and pattern recalculation. Proof of consent is set by D-019.

## D-017: What a reference record keeps (2026-12-04)
Question: whether the bank stores per-line patterns, anonymised whole profiles or something between. First design session (reference bank).
Options considered: A) patterns only; B) anonymised whole profiles; C) generalised records (firm group, school type, no city) plus patterns, with the "C-2" rules (original PDF deleted after approval; reference text never shown to users word for word).
Decision: a mix of B and C.
- Kept, because it shows quality: exact job titles, firm names, school names, city, numbers in bullets, the real wording of headline, About and bullets, skills, certifications, and years at each level.
- Removed, because it identifies the person: name, photo, contact details, profile URL, client names, internal product names, exact dates, and anything else Mohannad judges still points to one person when he reviews the record.
- The AI drafts each cleaned record; Mohannad approves or fixes it before it enters the bank.
- Both C-2 rules: the contributor's original PDF is deleted once the record is approved, and reference text is never shown to users word for word (tips paraphrase; only the AI and Mohannad see records).
- Each line's patterns are worked out from the approved records.
Why: specific details are what make the comparison and tips useful; Mohannad's review is the guard against re-identification.
Applies to: the reference bank, the review screen, the grading prompts (D-008) and the tips.

## D-016: No referral invites in version one (2026-12-04)
Question: whether users can invite others themselves. Raised by Mohannad with D-013.
Options considered: include referral invites in version one; leave them for a later milestone.
Decision: out of scope for version one; a later milestone may add them.
Why: referrals skip Mohannad's approval step, and the allowed list plus request link is enough for about 100 users.
Applies to: sign-up and access.

## D-015: Placeholder name and noindex on reachable pages (2026-12-04)
Question: whether the unlisted request-access link affects D-004, since a forwarded link lets strangers see the pages. Raised by Mohannad with D-013.
Options considered: leave pages as they are; show a neutral placeholder name and ask search engines not to list the pages.
Decision: the request-access and sign-in pages show a neutral placeholder name (Mohannad chooses it later), with no "LinkedIn" in the product name, logo or web address, and they carry a "noindex" setting so search engines don't list them. Plain descriptions such as "upload your LinkedIn PDF" are fine.
Why: keeps D-004 true even if the link is forwarded.
Applies to: every page a non-user can reach, and the domain choice.
Updated: the placeholder name is "Profile Benchmark", held in one setting (D-048).

## D-014: Cost guards (2026-12-04)
Question: how to keep AI costs under control with about 100 users. First design session.
Options considered: the design partner suggested two guards; Mohannad accepted both.
Decision: a monthly spending limit set in the Anthropic console, and a per-user cap of about 10 analyses a month enforced by the app. Cost estimates assume paid API usage (very roughly 10 to 15 US cents per analysis at current mid-tier prices). Mohannad's Max-plan API credits are not counted in any plan until he has checked his console billing, since the subscription and API usage may be billed separately.
Why: Mohannad pays for every analysis; the limits stop a bug or a heavy user from running up the bill.
Applies to: the analysis flow (cap check before calling the AI, a clear message when the cap is reached) and operations (console limit).

## D-013: How people get access (replaces D-003's "small invited group") (2026-12-04)
Question: D-003 assumed a small invited group; Mohannad now expects to be the only user at launch and about 100 users after release. How do people get access? First design session.
Options considered: A) invite-only allowed list; B) request access, then Mohannad approves; C) open sign-up (a public launch).
Decision: a mix of A and B. Only emails on an allowed list, which Mohannad manages, can sign up. There is also an unlisted "request access" link that Mohannad shares only in his outreach and with friends; it is not a public page. Requests go into a list, Mohannad approves them, and approved emails are added to the allowed list.
Why: Mohannad keeps control over who holds an account (and the AI bill) while making it easy for people he reaches out to to ask in.
Applies to: sign-up, sign-in, the request-access page, an admin view for Mohannad to manage the allowed list and requests. D-003 still applies for "hosted website with logins, not public".

## D-012: Canada first, and the certification lists (2026-12-04)
Question: which certifications the role data lists, given Mohannad is in Canada and most early users will be too. First design session.
Options considered: Mohannad set the list's starting point; the design partner proposed partial credit for certifications in progress, and he accepted.
Decision: Canada is the main market for version one. Certification lists are role data and start with:
- Shared Big Four (accounting): CPA (Canada) and its path (CPA candidate, CPA PEP, passed the CFE, practical experience), legacy CA, CMA and CGA (often written "CPA, CA"), ACCA, ACA (ICAEW), US CPA.
- Tax line: CPA In-Depth Tax Course.
- Technology and risk line: CISA, CISM, CISSP, CRISC, cloud certifications (AWS, Azure).
A certification in progress (for example a CPA candidate or a passed CFE) earns partial credit, not zero.
Why: early users are mostly Canadian students and early-career people, and many are partway through a designation.
Applies to: certification lists in role data, the certification criteria, and the brief. Canadian privacy law (PIPEDA, Quebec's Law 25) is handled with user data and hosting.

## D-011: Big Four scope and service lines (2026-12-04)
Question: whether the Big Four role is audit only or Big Four broadly. First design session.
Options considered: A) audit only; B) Big Four broadly as one role; C) technology consulting and tech risk instead of audit. Mohannad chose B in a two-layer form. Then, for how many lines in version one: A) all five; B) two (audit, technology and risk); C) audit only with the line structure built.
Decision:
- A role can have service lines, stored as role data. Big Four has them; FAANG SWE has none.
- Two layers of criteria: shared criteria judge every Big Four profile, and line criteria and certifications apply only to the line the user picks. The role data sets how the two layers are weighted.
- Line criteria are graded against that line's references only. Shared criteria may use the whole Big Four bank.
- The reference bank and D-010's "too thin" check are tracked per line. If a line is thin but the whole Big Four bank is not, the user sees the shared part of the score plus a plain message that line-specific scoring isn't available yet.
- Each line is shown with a short description and examples, because firms name their lines differently.
- Version one ships two lines: audit, and technology and risk. Tax, consulting (and possibly deals/transactions) are added later as data; a line without a rubric is not shown.
Why: one rubric can't fairly judge a tax specialist and a cloud consultant. Audit keeps the "different world"; technology and risk overlaps Mohannad's network so it fills fastest; two lines prove the line structure works.
Applies to: role data, role and line picker, scoring, reference bank, thin-bank warning, tests (made-up profiles per line).

## D-010: Warn when a reference bank is thin (2026-12-04)
Question: what the app does when a role has too few reference profiles to compare against. Raised by Mohannad when D-007 was rechecked (his network is mostly tech, so the Big Four bank may fill slowly).
Options considered: Mohannad stated this as a rule.
Decision: when a role's reference bank is too thin to trust, the app tells the user plainly instead of showing a confident score. How many profiles count as "too thin", and exactly what the user sees, are decided with the reference bank questions.
Why: a confident score built on a handful of references would mislead users.
Applies to: the results screen, the role picker and scoring for every role.

## D-009: Drift tests and their limits (2026-12-04)
Question: how the drift tests catch unstable AI grading, especially with the 1 to 10 scale from D-008. First design session.
Options considered: the design partner proposed four tests with numbers; Mohannad accepted them as proposed.
Decision: on the made-up test profiles:
1. Repeat test: grade each profile 5 times. Each judged criterion stays within a 2-point spread, and the total within 5 points.
2. Anchor test: profiles written to match the 1, 4, 7 and 10 descriptions land within 1 point of that anchor.
3. One-edit test: change one bullet in one section. Grades for every other section are unchanged, and the total moves only through that section and the whole-profile criteria.
4. Range test: each profile's total lands inside its expected range.
They run on demand or on a schedule, not on every pull request (D-008).
Why: the 1 to 10 scale wobbles slightly more than 1 to 5. These tests show it in numbers, and if they fail, the scale can be changed in rubric data.
Applies to: the AI test set and any change to prompts, rubrics or the model version.

## D-008: How the comparison, score and tips are produced (2026-12-04)
Question: how the app compares a profile, scores it 0 to 100 and writes tips, so the score can be explained. First design session.
Options considered: A) rules only; B) AI only; C) mix where code scores and the AI only writes tips; D) Mohannad's structured AI grading against a rubric with quote checks; D+) D with seven changes from the design partner.
Decision: D+, with all seven changes, plus two adjustments by Mohannad (1 to 10 scale; whole-profile criteria always re-graded):
- Each role has a rubric stored as data: criteria, weights, and descriptions of what a score of 1, 4, 7 and 10 looks like.
- Each criterion is either "measured" (plain code) or "judged" (AI). Measured: years of experience, time in each job and gaps (from dates), certifications (matched against a list in the role data), employers in the target group (list with aliases), degree level and field, profile completeness. Judged: impact in bullets, headline, About section, skill relevance, overall fit.
- The AI reads the PDF into fields; code computes all measured criteria from those fields.
- The AI grades each judged criterion 1 to 10 against several anonymized reference examples plus the role's summary pattern, never against a single profile. It returns structured output: the score, the exact quote it based the score on (or "not found"), and the gap compared with the references.
- Code checks the AI's output: quotes must appear in the profile after evening out spaces, line breaks and hyphens; "not found" must really be absent; scores must be in range. On failure the app retries at most 2 times, then shows a clear error.
- Code combines criterion scores and weights into the 0 to 100 score, so every point can be explained.
- Tips are written from the graded gaps only.
- Re-grading: each section-level grade is stored with a fingerprint of the section it judged. On re-upload, unchanged sections keep their old grade. Criteria that judge the whole profile (like overall fit) are re-graded whenever any part of the profile changed.
- The same PDF gets the same saved result, not a re-grade. The model version is pinned, and every result stores the model and rubric version; scores are only compared when both versions match.
- A set of made-up test profiles with expected score ranges catches drift. These tests call the real AI, so they run on demand or on a schedule, not on every pull request.
Why: code alone misses quality (impact, headline, fit), but free-form AI scores are jumpy and hard to explain. Facts stay in code, judgement goes to the AI under strict checks, and unchanged sections keep their grades so edits show real progress.
Applies to: profile reading, scoring, tips, result storage, rubric data for every role, and the drift test set.

## D-007: Target roles for version one (2026-12-04)
Question: which target roles version one covers. First design session.
Options considered: A) one role; B) two roles from different worlds; C) five or more roles.
Decision: B. Two roles: Big Four audit and FAANG software engineer. Adding a role later must be a data change (new role entry and reference bank), not a code change: no role names, role-specific rules or role-specific wording hard-coded in the app. A public website with more roles (option C) is a possible future step if this becomes a real product; it is not part of version one.
Why: two very different roles force the "pick your role" design to work properly from day one, while keeping hand-collected outreach realistic.
Applies to: role list, reference bank, scoring, tips, and anything that shows role names.
Rechecked (2026-12-04): Mohannad's contacts are mostly in SWE/CS/AI, so swapping audit for an AI/ML role was offered (options: keep; swap to AI/ML engineer; swap plus a made-up third role in tests). He kept the decision as it is: FAANG software engineer and Big Four, with no AI/ML role in version one. The slow-filling Big Four bank is handled by D-010. The Big Four role's scope was then widened from audit only to Big Four with service lines by D-011.

## D-006: How a user's profile gets in (2026-12-04)
Question: how a user's own profile gets into the app, given LinkedIn blocks logged-out access and forbids scraping. First design session.
Options considered: A) upload LinkedIn's "Save to PDF" file; B) paste profile text; C) LinkedIn's full data export (ZIP of CSVs). LinkedIn's official sign-in was ruled out because it only shares basic fields.
Decision: A. The user uploads their LinkedIn "Save to PDF" file. No paste-text fallback and no data-export path in version one.
Why: one click for the user, a consistent format, and the same format reference contributors send, so both sides of the comparison come in the same way.
Applies to: the upload screen and the step that turns a PDF into profile fields. Whether the original PDF is kept after the fields are extracted is decided separately.

## D-005: Reference bank is consent-only (2026-12-04)
Question: where the real high-end profiles in the reference bank come from. Set by Mohannad in the first design session.
Options considered: Mohannad stated this as a project rule; scraping and bought data were ruled out from the start.
Decision: every reference profile is contributed with the person's consent. Mohannad reaches out personally (LinkedIn message or email) to people in the target jobs and asks if they'll share their profile, for example as LinkedIn's "Save to PDF" file. No scraping, no bought or third-party data, no automated messaging.
Why: legal and ethical. LinkedIn's terms forbid scraping, and the app must not hold other people's data without their agreement.
Applies to: how the reference bank is filled and grown. Consent record, withdrawal, anonymising and storage format are decided separately.

## D-004: Working name only (2026-12-04)
Question: whether "LinkedIn Analyzer" is the product name. Raised in the first design session (LinkedIn's brand rules generally don't allow other products to use "LinkedIn" in their name).
Options considered: keep the name; treat it as an internal working name.
Decision: "LinkedIn Analyzer" is an internal working name only. The product gets a real name later, before anything goes public.
Why: avoids a trademark problem once the app is public.
Applies to: repo and code can keep the working name for now; anything public-facing (domain, page titles shown to strangers, store listings) waits for the real name.

## D-003: Who uses version one (2026-12-04)
Question: who uses the first version, and what kind of app it is. First design session.
Options considered: A) just Mohannad, local on his PC; B) Mohannad plus a small invited group, hosted website with logins; C) anyone, public website.
Decision: B. A hosted website with logins, for Mohannad plus a small invited group of friends and classmates. Not open to the public.
Why: Mohannad wants real feedback from other people early.
Applies to: hosting, sign-in, how users' profiles are stored and protected, and who pays for AI calls.
Updated: the "small invited group" part was replaced by D-013 (allowed list plus an unlisted request-access link, about 100 users after release).

## D-002: Secrets come only from environment variables (2026-12-04)
Question: where API keys (for example an AI model key) live. Set by Mohannad in the first design session.
Options considered: Mohannad stated this as a project rule; no alternatives were weighed.
Decision: API keys and other secrets are read only from environment variables (or a git-ignored local file such as `.env`). They never appear in the repo, a pull request, an issue or a chat.
Why: the repo is public; a leaked key can be used by anyone and run up costs.
Applies to: all code, tests, CI and docs.

## D-001: No real LinkedIn data in the repo (2026-12-04)
Question: what data may be committed, given the GitHub repo is public. Set by Mohannad in the first design session.
Options considered: Mohannad stated this as a project rule; no alternatives were weighed.
Decision: no real LinkedIn data ever goes in the repo: no profiles, data exports, PDFs, CSVs, screenshots, or the raw reference profiles used to build the reference bank. Tests use made-up profiles only. Every folder that holds real data is listed in `.gitignore`.
Why: the repo is public, and these files hold personal data about Mohannad, users and the people in the reference bank.
Applies to: the whole repo, including tests, fixtures, examples and docs.
