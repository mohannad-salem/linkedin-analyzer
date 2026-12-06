# Feature: Reference bank intake (milestone 1)

Goal: Mohannad can safely take in contributors' profiles on the live site. He signs in as admin, records a contributor and their consent, uploads their LinkedIn PDF, reviews and approves an AI-drafted cleaned record, handles withdrawals, and sees how many approved references each bank and stage has. When this is done, real outreach can start (D-035).

Decisions this builds on: D-001, D-002, D-005, D-007, D-011, D-015, D-017 to D-022, D-026 to D-051. Answers to the planning questions: D-043 to D-051.

## Acceptance criteria

### Setup and deployment
1. The app is a Django 5.2 project on Python 3.13, managed with uv, and runs locally with Postgres in Docker (D-028, D-033).
2. The repo contains Render configuration for three parts in the Ohio region: a web service, a background worker (django-q2 using Postgres) and a managed Postgres database (D-029).
3. Every secret (Django secret key, Anthropic API key, email service key, database URL) comes from environment variables. The app refuses to start in production if any required one is missing, and the error names the missing variable without printing any value (D-002).
4. `.gitignore` covers `.env`, uploaded files, any local data folder and PDFs outside the made-up test fixtures folder. Every test profile and PDF is made up and clearly marked as fake (D-001).

### Sign-in
5. Sign-in uses django-allauth with a 6-digit code sent by email. Only emails on the allowed list get a code. Any other email sees the same neutral "if this email is allowed, a code is on its way" message, so the page doesn't reveal who is on the list (D-013, D-031).
6. A code expires after 10 minutes. After 5 wrong tries the code stops working and a new one must be requested (D-031, D-039).
7. The admin area can't be reached without an authenticator-app second step. Setting it up shows recovery codes once, and one recovery code can be used in place of the authenticator (D-031).
8. Mohannad can add and remove allowed emails in the admin area.
9. In development, sign-in emails print to the terminal. In production they go through the transactional email service (D-033).
10. The sign-in page shows the placeholder name, not "LinkedIn Analyzer", has "noindex" set, and has no "LinkedIn" in its title or logo (D-015).

### Role data (read-only)
11. Role data files in the repo (TOML, D-038) describe: FAANG software engineer (no lines); Big Four with two lines, audit and technology and risk, each with a short description and examples; the stages entry, 2-5 years and senior with each stage's rule; the location rule (Big Four Canada-based, FAANG anywhere); and the thresholds 10 and 20 (D-007, D-011, D-020, D-021, D-022). Rubrics are not part of this milestone.
12. A management command loads the role data files into the database. Running it twice gives the same result. A file with a missing or malformed field fails with a message naming the file and field.
13. The admin area shows role data read-only: no add, edit or delete (D-034).
14. A test loads a made-up third role from test fixtures, with lines and stages, and shows it works end to end in this milestone's features with no code change (D-007).

### Consent and contributors
15. Consent message version 1 (the approved text in `docs/consent/contributor-consent-v1.md`) is stored in the app with its version number. The admin shows consent versions read-only. A version that any contributor has agreed to can't be changed (D-019).
16. The contributor list is admin-only. Each entry has name, contact, date of consent, consent version, channel (email or LinkedIn message) and a short exact quote of their agreement; all are required (D-019, D-027).

### Upload, draft and review
17. For a contributor, Mohannad can upload one PDF (PDF files only, up to 5 MB). The file is stored privately: it can't be reached by any web address, and it is never in the repo (D-026, D-039).
18. After upload, the worker extracts the text with pypdf and asks the AI (model name from settings, pinned version, D-032) to draft a cleaned record per D-017. The draft has the kept fields, a suggested bank (role and line) and a suggested stage. In tests the AI is replaced by a fake.
19. Before the draft is shown, code checks it for identifying details: the contributor's name and contact from the contributor list, any LinkedIn profile web address, email addresses, phone numbers and exact dates (day or month with a year). Any hit is highlighted on the review screen as "possible identifying detail" (D-017).
20. If the draft fails, or isn't ready 5 minutes after upload, the admin sees a clear error and can retry (D-030 applied to drafts).
21. On the review screen Mohannad can edit every field, change the bank, line and stage, and see the bank's location rule next to the record's city (D-022). He can approve or reject.
22. On approval, the original PDF is permanently deleted from storage, and a test checks the file is gone. The approved record is saved in the reference bank (D-017).
23. On rejection, the PDF and the draft are permanently deleted, and the contributor entry is marked "not used" with the date (D-036).
24. A reference record holds no name, contact, profile address or any link back to the contributor. The only link between a person and their record is in the contributor list (D-018). A test checks the reference record table has no such fields.

### Withdrawal
25. One admin action withdraws a contributor. It deletes their reference record and any pending PDF or draft, updates the counts, and reduces the contributor entry to name, "withdrawn" and the date. Contact, quote and record link are cleared (D-019).

### Counts
26. The admin shows approved reference counts per bank (role and line) and per stage, each with a status: "off" (under 10), "early" (10 to 19) or "on" (20 or more). For Big Four it also shows the count across both lines per stage, which the shared criteria use (D-011, D-020, D-021).
27. Only approved records count. Drafts, rejected and withdrawn records don't. A withdrawal that drops a bank and stage below 10 shows it as "off" again (D-020).

### Checks
28. `uv run pytest`, `uv run ruff check .`, `uv run ruff format --check .` and `uv run mypy .` all pass. No test calls the real AI.

## Out of scope
- Anything for users other than Mohannad: the request-access page, user uploads, scoring, results and tips (milestone 2 onward).
- Rubrics, judged criteria and per-line patterns beyond counts (milestone 2).
- Per-user monthly cap, user privacy notice, "Delete my data", inactivity warnings and deletion (they arrive with user features).
- A "contribute your profile" page (D-026).

## Mohannad's setup before the first real contributor PDF goes in

Workers can't do these; they need your accounts.

1. **Anthropic console:** create an API key for this project only, and set a monthly spending limit (D-014). Check whether your Max plan's credits apply to API usage; until you've checked, assume they don't (D-014).
2. **A domain:** a neutral placeholder domain with no "LinkedIn" in it (D-015). The email service needs it so sign-in codes don't land in spam.
3. **Email service:** create a Resend account, add the domain and its DNS records, and get an API key (D-045).
4. **Render:** create an account, connect the GitHub repo, create the services from the repo's Render configuration in Ohio, and check the Postgres plan's backups and the current prices (D-029). Backups keep deleted data for 3 days (Hobby workspace) or 7 days (Professional); the consent message says "up to 7 days". Don't download database exports holding real data (D-046).
5. **Render environment variables:** the Anthropic API key, `RESEND_API_KEY`, the Django secret key, the allowed host (your domain) and the model name. Enter them only in Render's settings, never in the repo or a chat (D-002). Also set `DJANGO_ENV=production` explicitly, on the web service and the worker (D-043).
6. **First admin account:** create it, add your email to the allowed list, set up the authenticator app, and save the recovery codes in your password manager (D-031).
7. **GitHub:** turn on secret scanning and push protection for the public repo, so a key pasted by mistake is blocked.
8. **Consent message:** version 1 is approved (2026-12-06). Create a contact address on the neutral domain and use it only in the messages you send; the repo keeps the placeholder (D-041). Consider a quick check by someone who knows Canadian privacy law.
9. **Smoke test with a made-up PDF:** upload a fake profile, approve it, withdraw it, and check that the PDF is gone and the counts went up and down. Only then upload a real one.
