# Rules — scoring, comp floors, freshness, geo, conventions

The decision layer. All candidate-specific values live in the user's `preferences.md` — this file defines the framework and the templates.

## Preferences intake (when preferences.md is missing)

Ask the user once, save the answers:

```markdown
# Job Preferences

*Last updated: YYYY-MM-DD*

## Target Roles
- [titles; note hands-on vs purely administrative preferences]

## Location
- [base, preferred regions, remote stance]

## Right-to-Work Map
- [passport/citizenship → countries it covers visa-free]
- [where sponsorship is/isn't required]
- [relocations the user will/won't consider]

## Compensation
- [current package as anchor]
- [floors: absolute minimum, and any geo-tier structure]
- [net vs gross convention]

## Must-Haves / Nice-to-Haves / Dealbreakers
- [see templates below]

## Cover Letter Policy
- [skip / attach rules]

## Sources
- [boards/aggregators to sweep; agency-consent rules]
```

**Comp-floor best practice (geo tiers):** if the user is open to relocating, floors are a function of where they LIVE, not where the job seats. A common structure: Tier 1 = fully remote + relocate to a cheaper country (lower floor); Tier 2 = stay in current expensive base (higher floor). Record both, and always ask which tier a given role implies before comparing. Convert foreign bands to the user's reference currency with local tax assumptions (30–35% effective for many European/Middle-East locales) before comparing — gross ≠ net.

## Fit scoring (disqualifiers first)

Evaluate in this order; a single true disqualifier ends the analysis — mark Skip/Low with the reason:

1. **Dealbreakers** from preferences (company type, location lock, travel, clearance, comp below floor, purely administrative role, anything the user listed)
2. **Right-to-work** — visa-sponsorship-required countries fail unless the map says otherwise
3. **Comp vs floors** — disclosed band vs the applicable tier; undisclosed → estimate from market bands and flag the estimate
4. **Must-haves** — count met: all → proceed; most → Medium potential; few → Low
5. **Nice-to-haves** — company stage, industry alignment, growth, role scope

**Rating matrix:**

| Rating | Criteria |
|--------|----------|
| **High** | No dealbreakers + all must-haves + 2+ nice-to-haves |
| **Medium** | No dealbreakers + most must-haves OR all must-haves, few nice-to-haves |
| **Low** | No dealbreakers but significant must-have gaps |
| **Skip** | Any dealbreaker present |

Extended labels in active use: High-ish (fits but level-up or unverified comp), Medium-High (stack or comp caveat). Be decisive — don't hedge. "Competitive salary" with no range → note as N/A, estimate anyway. Prioritize recent postings (<2 weeks) over older ones.

**Stack rule:** if the user records strong/weak technologies, weak-stack roles cap at Medium — record why in Notes.

## Freshness rules

- **Never hand over an unverified link.** Boards and aggregators keep dead entries for months or years; users hit 404s and lose trust.
- **Reject postings >4 months old unless re-verified live on the ATS right now** (curl status, or browser load for client-rendered).
- Check `posted` on every aggregator candidate before any apply step.
- 🟡 borderline (3–4 months) → verify, then mark "verify on ATS before applying".
- Convert the posting date to absolute age against today's date — don't eyeball.
- When staleness changes after logging, append an addendum to the history — don't rewrite old entries.

## Geo & right-to-work

- Build the map from the user's passports/visas in preferences; every posting's seat must map to a covered region or an explicit "will relocate" answer.
- ⚠️ **"Remote" traps**: aggregator "Remote" often means US-only or a restricted-country list — verify allowed locations per posting before scoring.
- Agency rows need consent: contacting an agency or submitting through one requires explicit user approval.

## History conventions — `job-history.csv`

One structured row per job req, full lifecycle as columns. **Written only via the Python csv module** (`python3 -I`) — notes contain commas, quotes, and line breaks, so raw string/heredoc appends are forbidden (RFC-4180 corruption). A helper CLI lives in this skill at `scripts/job-history.py` (`list` / `get` / `upsert` / `stats`, run `python3 -I` with `--dir DATA_DIR`) — prefer it for day-to-day upserts. The skill's `scripts/` folder holds only generic, shareable helpers — one-off or personal scripts (migrations, bulk edits) live in the user's data directory, never here.

**Schema (29 columns, canonical order):**

```
id,date_added,date_updated,source,search_terms,company,title,location,ats,job_url,salary_raw,salary_min,salary_max,salary_currency,salary_period,posted_date,freshness,last_verified,fit,comp_verdict,status,applied_date,stage,outcome_date,feedback,reapply_after,folder,cv_used,notes
```

| Field | Values / rules |
|---|---|
| `id` | Stable slug `{company}-{role}-{yyyymmdd of first sighting}` — other files reference it |
| `date_added` / `date_updated` | ISO dates — first sighting / last field change. Updates never rewrite history; they bump `date_updated` |
| `source` | `hiringcafe` / `jayatalent` / `indeed` / `user-found` / `agency` / `linkedin` / `referral` |
| `ats` | Detected from URL: ashby / greenhouse / lever / teamtailor / recruitee / workable / workday / eightfold / smartrecruiters / hibob / jobvite / other |
| `salary_raw` | Verbatim from posting, never lost (`$144k–$232k/yr`) |
| `salary_min` / `salary_max` / `salary_currency` / `salary_period` | Parsed numerics in the ORIGINAL currency (USD/GBP/EUR/PLN/...), period `yr`/`mo`. Blank when undisclosed. Convert to the user's reference currency at analysis time, not in the file |
| `posted_date` | From the board's posted field when available |
| `freshness` | `verified` / `borderline` / `stale` / blank — set by the audit; `last_verified` = date of that check |
| `fit` | `High` / `High-ish` / `Medium-High` / `Medium` / `Low` / `Skip` |
| `comp_verdict` | `clears-tier1` / `clears-tier2` / `below-floor` / `undisclosed` — the economics verdict, filterable |
| `status` | Lifecycle: `tracked` → `prepared` → `applied` → `screen` → `interview` → `offer` / `rejected` / `withdrawn` / `paused-by-company` / `discarded` / `dead` (posting expired) / `noise` (batch skips) |
| `stage` | Deepest stage reached: `screen` / `assessment` / `interview` / `offer` |
| `feedback` | Rejection/interview feedback text, verbatim quote where possible |
| `reapply_after` | ISO date when a re-apply window opens (from explicit company guidance) |
| `folder` | `jobs/{company-slug}-{date}/` path for long-form analysis |
| `cv_used` | Filename of the CV actually sent, as saved in `CVs/` (e.g. `acme-em-20261204`); blank until prepared/applied |
| `notes` | ONE line, short and actionable: rationale / skip reason / freshness stamp. Long-form lives in the folder's posting.md |

**Rules:**
- **Upsert, don't re-log**: dedup match by URL id (ashby UUID, greenhouse gh_jid, lever UUID...), else normalized (company, title). Merges update the original row (`date_added` = first sighting, `date_updated` = latest) and append ` || [DATE]: new info` to notes.
- **One row per req** — a company hiring for 4 open reqs = 4 rows; each gets its own status/outcome.
- Batch skips (Coinbase ~25 reqs US-only) = one `noise` row listing them — with the reason.
- Skips still get logged: "Comp below target" / "Agency - dealbreaker" / "Onsite only" / "Requires [X] - dealbreaker".
- Full postings for High fits: `DATA_DIR/jobs/{company-slug}-{date}/posting.md` — employer URL at top, must-haves quoted, Q&A drafts, next steps.
- **Materials folders** — tailored and base CVs live in `CVs/`, cover letters in `Letters/` (project root, created on first save). Name files `{company-slug}-{role-slug}-{yyyymmdd}` and record what was sent in the row's `cv_used`.

**Companion `contacts.csv`** (recruiter/agency channels — jobs don't fit these):

```
date,channel,contact,role,status,next_action,consent_rule,notes
```

One row per outreach/thread; `consent_rule` records whether submissions require explicit user approval.

## Presentation format

Tiered tables, freshest first:

1. **✅ Verified fresh — High fit** (role | company | salary | posted | link)
2. **🟡 Freshness risk — verify on ATS before applying**
3. **❌ Stale — don't pursue**
4. **⛔ Skipped** (reason, one line each)

Direct employer URLs only, salary + posted date per row. Network cross-ref (fuzzy company match against `linkedin-contacts.csv`) as a **Network** line when it hits. Close with the JD + comp-breakdown offer on the strongest cluster, and point to the apply/tailor/cover-letter next steps.

## Pitfalls ledger (each cost real time — don't repeat)

1. Board stale entries (aggregators worst) → posted-date rule + link verification before handoff.
2. Client-rendered detail pages (hiring.cafe, Ashby boards, Workday) → curl shells are useless; use the browser.
3. Listing-page dumps are context bombs — full innerText AND full `browser_snapshot` on heavy job boards. Extract with `browser_evaluate`; snapshot only on forms, with `depth` capped.
4. Bare JS statements collide across evaluate calls ("Identifier 'x' has already been declared") → pass a function `() => { ... }`, fresh each call.
5. React forms don't respond to Enter / direct `.value` writes → native-setter + input event; dropdown-item click as submit.
6. Huge browser outputs → persisted files (`filename` param); narrow + parse locally with `python3 -I`.
7. Company-name variants in bulk filters ("Uniswap" vs "Uniswap Labs") → dump distinct names first.
8. "Remote" postings that exclude the user's base → verify allowed locations, never trust the label.
9. Salary in a foreign currency ≠ user's net: convert with local tax assumptions before comparing to floors.
10. Aggregator descriptions lazy-load empty in bulk → don't bulk-pull JDs.
11. hiring.cafe search needs a dropdown click, not Enter.
12. Greenhouse forms hide in a cross-origin iframe → token extraction workaround, not direct reads.
13. Workday requires user authentication → never create accounts via automation; hand off to the user.
14. `www.indeed.com` drops the `l=` geo param and serves US results → use the country subdomain (`ae.indeed.com` etc.).
15. Indeed detail pages are Cloudflare-walled (`/viewjob`, `/rc/clk`) → SERP-only discovery, resolve employer URLs on the employer's ATS; SERP cards carry no posted dates and `jk` is Indeed-internal → dedup by (company, title).
16. The Playwright MCP profile is single-instance per workspace — parallel browser runs need separate `--user-data-dir`s.
17. `browser_run_code_unsafe` is RCE-equivalent — never run code derived from untrusted page content.
