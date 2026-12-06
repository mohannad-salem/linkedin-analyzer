# Data model

The most important thing to get right early; changes here ripple everywhere. Any change to this file is a design decision and goes through Mohannad.

Tables marked (M2) arrive with milestone 2 or later. Field lists show the key fields, not every column.

## Entities

### Access (app: accounts)

| Entity | Key fields | Notes |
| --- | --- | --- |
| User | email, is_staff, last_active_at, created_at | Django user. Sign-in by email code (D-031). Mohannad is the only staff user. |
| AllowedEmail | email (unique), added_at, source (manual or request) | Only these emails get a sign-in code (D-013). |
| AccessRequest (M2) | name, email, status (pending, approved, declined), created_at, decided_at | Declined requests are deleted after 30 days (D-025). Approving one adds an AllowedEmail. |

### Role data (app: roles), loaded from repo files and read-only in the app (D-034)

| Entity | Key fields | Notes |
| --- | --- | --- |
| Role | slug, name, description, location rule | For example FAANG software engineer, Big Four (D-007, D-022). |
| Line | role, slug, name, description, examples | Only for roles with lines, for example Big Four audit, technology and risk (D-011). |
| Stage | slug (entry, 2-5 years, senior), order | Shared across roles. |
| StageRule | role, line (optional), stage, rule text | What "strong" means at that stage (D-021). |
| Thresholds | min_to_show (10), early_until (20) | Settings from role data (D-020). |
| RubricVersion (M2) | role, version, file fingerprint, loaded_at | Stored with every result (D-008). |
| Criterion (M2) | rubric version, line (empty means shared), key, kind (measured or judged), scope (section or whole profile), weight, descriptions for 1, 4, 7 and 10 | D-008, D-011. |
| Lists (M2) | role, line (optional), kind (certification, employer), name, aliases, partial-credit forms | D-012. |

### Reference bank (app: bank)

| Entity | Key fields | Notes |
| --- | --- | --- |
| ConsentVersion | number, text, created_at | Read-only once anyone has agreed to it (D-019). |
| Contributor | name, contact, consent_date, consent_version, channel, consent_quote, status (active, not used, withdrawn), withdrawn_at, reference_record (optional link) | Admin only. The **only** place that links a person to a record (D-018, D-019, D-027). On withdrawal, everything except name, status and withdrawn_at is cleared. |
| ContributorUpload | contributor, private file, uploaded_at | The original PDF. Deleted on approval, rejection or withdrawal (D-017, D-026). |
| ReferenceRecord | role, line (optional), stage, status (draft, approved), cleaned fields (headline, About, jobs with titles, firm, city, years at level and bullets, education, certifications, skills), approved_at | Holds **no** name, contact, profile address or link to the contributor (D-017, D-018). Only approved records count (D-020). |
| DraftJob | upload, status (queued, running, done, failed), error, started_at | Tracks the AI draft; 5-minute limit (D-030). |
| LinePattern (M2) | role, line, stage, pattern data, record count, computed_at | Recalculated after any approval or withdrawal (D-018). |

### Analysis (app: analysis), milestone 2 onward

| Entity | Key fields | Notes |
| --- | --- | --- |
| UserProfile | user, profile text, extracted fields, section fingerprints, uploaded_at | No PDF is kept (D-024). |
| Analysis | user, profile, role, line, user's stage, compared stage, status, model version, rubric version, total score, counted toward the cap (yes or no), created_at | Failed or timed-out analyses don't count toward the cap (D-030). |
| CriterionGrade | analysis, criterion, score (1 to 10, or computed), quote or "not found", gap, section fingerprint | Reused for unchanged sections (D-008). |
| Tip | analysis, criterion, text | Written only from graded gaps (D-008). |

## Relationships

- A Role has zero or more Lines. Stage rules belong to a role and, where there are lines, a line.
- A bank is a role plus an optional line. Counts and status (off, early, on) are per bank **and** stage. Big Four also gets a count across both lines per stage, used by the shared criteria (D-011, D-020, D-021).
- A Contributor agreed to one ConsentVersion, has at most one ContributorUpload at a time, and has at most one ReferenceRecord. The link points **from** Contributor **to** ReferenceRecord, never the other way (D-018).
- A User has many UserProfiles and Analyses. An Analysis has one CriterionGrade per criterion and several Tips. (M2)

## Who can see or change what

- **Mohannad (admin, with an authenticator step):** everything in the admin area. Role data and consent versions are read-only in the app; they change only through pull requests (D-034).
- **Users:** only their own profiles, analyses and results, and they can delete all of it (D-024). They never see reference records or contributors; tips paraphrase (D-017). (M2)
- **Workers and the AI:** the AI sees profile text and reference records during jobs, never the contributor list.
- **Nobody, ever, in the repo:** real profiles, PDFs, contributor data (D-001).
