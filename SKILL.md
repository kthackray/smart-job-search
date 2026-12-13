---
name: smart-job-search
description: Runs a personalized job-search sweep across crawled boards (hiring.cafe, Jaya Talent; Indeed on request) and any employer ATS, with fit scoring against the user's preferences, comp-floor economics, right-to-work mapping, posted-date freshness verification before any link is shown, direct employer URLs only (never board links), full logging to job-history.csv, tailored resumes, cover letters, and application-form support. Use when the user asks to search jobs, run a daily sweep, mine a job source, evaluate a posting, get links/comp estimates, tailor a resume, write a cover letter, fill an application form, or refresh/re-verify the jobs already in history (update-jobs).
---

# Smart Job Search

End-to-end job-search engine: source mining, fit evaluation, application materials, and form filling. All candidate-specific criteria live in the user's data directory — the engine itself contains none, so it's shareable as-is.

Reference files (read the one you need when you reach that step):

- `references/site-recipes.md` — crawl recipes per site (hiring.cafe, Jaya, Indeed, Ashby, Greenhouse, Lever, Teamtailor, Recruitee, generic client-rendered ATS) + browser mechanics
- `references/rules.md` — fit scoring, comp floors, freshness rules, geo/right-to-work, history conventions, pitfalls ledger
- `references/writing.md` — resume tailoring + cover letter frameworks (accuracy rules, AI-pattern kill list)
- `references/apply-workflow.md` — application data contract, field matching, form filling, submit confirmation

## Priority hierarchy (when instructions conflict)

1. **Accuracy** — never fabricate, inflate, or assume facts not in the source materials
2. **User corrections** — explicit corrections override all generated content
3. **Workflow steps** — follow this skill's steps as written
4. **Writing quality** — clear, concise, human-sounding language
5. **Output format** — consistent section headers per the Response Formats
6. **Tone and style** — professional but approachable; match the role's seniority

## 0. Resolve config (every run)

**Data directory** — `DATA_DIR` = `.smart-job-search/` in the project root; ask the user if it doesn't exist (some users keep their data dir under a different name). Create the folder on first run.

**Preferences** — read `DATA_DIR/preferences.md`. If missing, run the intake before searching (use the template in `rules.md`): target roles, comp floors, right-to-work map, must-haves, nice-to-haves, dealbreakers, source preferences. Save the answers — every later run reads this file instead of re-asking.

**Update check** — keep the engine fresh without slowing runs. If `DATA_DIR/.last-update-check` holds today's date (`YYYY-MM-DD`), skip; otherwise check once, then write today's date to that file:
- Skill dir is a git repo (dev install): `git -C {skill_dir} fetch --quiet origin`, then `git -C {skill_dir} rev-list --count HEAD..origin/main`. Count > 0 → tell the user "skill update available: N commits behind" and offer `git pull --ff-only`. The user confirms before pulling — never auto-pull.
- Plugin install (skill dir has no `.git`): no cheap remote check exists — remind the user that marketplace installs don't auto-update and suggest `claude plugin update smart-job-search@smart-job-search`.
- On any network failure, skip silently. This check must never block or fail a search.

**Files by step** (missing required file → ask the user, don't guess):

| File | Search | Evaluate | Resume | Cover letter | Apply |
|------|:---:|:---:|:---:|:---:|:---:|
| `preferences.md` | Required | Required | — | — | — |
| `job-history.csv` | Required | — | — | — | Updated |
| `CVs/` (base + tailored CVs, project root) | — | — | Required | — | Updated |
| `Letters/` (cover letters, project root) | — | — | — | Updated | Updated |
| `resume/` or `resume.md` | — | Recommended | Required | Required | Required |
| `profile.md` (work history) | — | — | Recommended | Recommended | — |
| `linkedin-contacts.csv` | Optional | Optional | — | — | — |
| `application-data.md` | — | — | — | — | Created if missing |
| `crawled-jobs.csv` | — | — | — | — | Written by workflow F, read by the viewer |

## Workflow

### A. Search sweep
1. Load context: `preferences.md` + recent rows from `job-history.csv` (last 2–3 sweeps) for dedup. Search terms: from the invocation arg, else the preference target roles.
2. Sweep sources. Default: hiring.cafe + Jaya Talent; Indeed only on request (lower hit-rate — see `site-recipes.md`). Use `site-recipes.md` for each. Single-source mining on request.
3. Extract structured data only (title, company, location, salary, posted, URL). Large outputs get persisted to files — narrow the filter and re-run rather than dumping.
4. Dedup vs history (match by URL id, else company+title). New reqs at a logged company = new rows; note "deduped vs [date]".
5. **Freshness audit before anything is clickable**: reject >4-month-old postings unless re-verified live on the ATS right now; check `posted` on every aggregator candidate; verify links (curl status or browser load) before handing them over.
6. Score fit — `rules.md` rubric, disqualifiers first. A single true dealbreaker ends it.
7. Log everything: **upsert rows into `job-history.csv`** (schema + conventions in `rules.md`). New sighting = insert; verdict or status change = update that row's fields + `date_updated`. Use the helper `scripts/job-history.py` (`upsert`) or the Python csv module (`python3 -I`) — never raw string appends.
8. Present: tiered tables — ✅ verified fresh High → 🟡 freshness risk → ❌ stale → ⛔ skipped. Direct employer URLs only. Optional **Network** line from `linkedin-contacts.csv` fuzzy company match. Close by offering the breakdown/apply on the strongest cluster.

### B. Posting deep-dive
On request (or for High fits): pull the full JD (JSON-LD or browser extraction), save to `DATA_DIR/jobs/{company-slug}-{date}/posting.md` with the employer URL at top, then deliver: must-haves, comp analysis vs floors (estimate and flag if undisclosed), fit verdict, apply strategy.

### C. Tailored resume
Follow `writing.md`. Always tailor from the posting + `profile.md`/resume; strict accuracy rules (reframe only what's documented, never invent); critique pass before presenting; save to `CVs/` in the project root as `{company-slug}-{role-slug}-{yyyymmdd}` (the base CV lives there too); update `profile.md` whenever the user corrects a fact.

### D. Cover letter
Follow `writing.md`. 250–350 words, human voice, hyphens never em dashes, every achievement supported by the resume, company-attribution lock. Save to `Letters/` in the project root (same filename convention as CVs).

### E. Application
Follow `apply-workflow.md`: scout the form → generate missing materials → scan all fields → propose answers ONCE → fill → explicit user confirmation before submit → log `applied.md` + update history. **The user confirms and submits.** File uploads (PDF/DOCX) are manual — give the user the path.

### F. Job refresh (`update-jobs`)
Run when the user asks to update/refresh/re-verify all jobs (or `/smart-job-search update-jobs [filter]`, where filter is an optional status/company scope, e.g. `update-jobs tracked`). Re-verifies every `job_url` in `job-history.csv` and updates rows in place:

1. **Select rows** — all rows with a non-empty `job_url`, minus `status=dead` rows (include those only with `--all`). Empty URL = nothing to verify; note it in the report.
2. **Batch by ATS host** — verify host-by-host, never interleaved; max ~10 per host per run, then continue in a second pass. No hammering.
3. **Verify per `site-recipes.md` posting-pages table**: curl for server-rendered boards (Greenhouse, Lever, Recruitee, Teamtailor), browser load for client-rendered (Ashby, Workday, Eightfold, generic). Dead = 404, "no longer accepting applications", or a redirect landing on the board root / careers index instead of the posting.
4. **Swap board URLs for employer URLs** — any row still carrying an aggregator/board link gets the direct employer URL resolved and written over it (hard rule: board URLs are never shown).
5. **Update each row** via `scripts/job-history.py` (`upsert`): `last_verified=today`; `freshness=verified|stale|dead`; `status=dead` when confirmed gone; append a note with what changed (redirect target, new URL, "removed from ATS"). Rows are never deleted — dead rows keep their history.
6. **Log every crawl result** to `DATA_DIR/crawled-jobs.csv` (upsert, keyed by the history row's `id` — newest result per job wins). Columns: `id, verified_date, company, title, ats, url, final_url, http_status, result, row_status, note` where `result` ∈ `live | moved | dead | error` and `row_status` is the history row's status at crawl time. Create the file with headers on first run. This feed powers the viewer's **Crawled** tab.
7. **Report**: one table — company | title | old state → new state | new URL if changed. Only fresh verified links are offered as clickable; stale/dead are listed but not linked.

### G. Job history viewer
`scripts/viewer.html` is a zero-backend, zero-build HTML/JS UI over the data dir (pure client-side; no candidate data inside the skill file). Two tabs: **History** (`job-history.csv`) and **Crawled** (`crawled-jobs.csv` from workflow F). Data loads two ways: served over HTTP it auto-fetches both CSVs; opened as `file://` it shows a drag-and-drop zone (drop either CSV). Serve with `python3 -m http.server -d .smart-job-search 8642` → `http://localhost:8642/viewer.html`. Board URLs are never rendered as clickable links (hard rule upheld in the UI). Offer to open it after logging rows or running workflow F.

**Reply footer (every reply, no exceptions):** every reply produced while this skill is active — final reports AND short interim progress updates mid-workflow — ends with the one-line viewer pointer `📊 Viewer: http://localhost:8642/viewer.html`. Append the serve one-liner (`python3 -m http.server -d .smart-job-search 8642`) whenever the server isn't already running.

## Hard rules

- **Never show board/search-engine URLs (hiring.cafe, aggregators) to the user** — resolve direct employer URLs first.
- **Never send email** — drafts only, explicit confirmation required before any send.
- **Agency/recruiter-channel submissions need explicit consent.**
- **Verify before the user clicks.** Freshness audit is not optional.
- **The user confirms before anything is submitted.** No auto-submit, ever.
- Board timestamps may be UTC — convert to the user's timezone before reporting any time.
- When the user asks "what do you think", apply disciplined critical thinking: disqualifiers first, verdict with confidence, what would change it.
- Learn from feedback: recurring corrections (new dealbreakers, comp minimums, style prefs) → update `preferences.md`.
