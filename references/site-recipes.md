# Site Recipes — source mining + ATS form mechanics

Browser = [Playwright MCP](https://github.com/microsoft/playwright-mcp) driving headed Chrome. Recipes were proven during Nov–Dec 2026 crawls and applications under a different automation MCP (cmux-cua), then migrated to Playwright MCP on 2026-12-13: ⚠️ = proven under the previous setup, not yet re-verified under Playwright (selectors and extraction JS transfer verbatim — only tool names differ); ✅ = re-verified live under Playwright.

## Browser mechanics (read first)

**Setup (once per machine).** Register the server and let it manage its own browser — never drive the user's daily browser:

```bash
claude mcp add -s user playwright -- npx @playwright/mcp@latest --browser chrome
```

Headed real-Chrome channel, never `--headless` (anti-bot posture). The default profile is persistent and per-workspace (`~/Library/Caches/ms-playwright/mcp-chrome-{workspace-hash}` on macOS) — one browser instance per profile: parallel runs need their own `--user-data-dir`.

**Navigation & tabs.** `browser_navigate` goes straight to a URL. Multi-tab work is explicit: `browser_tabs` (`list` / `new` / `close` / `select`) — no tab-guessing by URL substring, no duplicate-tab cleanup.

**Extraction discipline (evaluate-first):**
- `browser_evaluate` runs a JS function on the page: pass `() => { ... }` (never bare statements) and `format: "json"` or `"string"`. Selectors and extraction JS transfer verbatim across automation tools — only the invocation shape changes.
- Return compact structured rows, never full-page text. Broad dumps blow output limits (a 290KB return got persisted to a file) → narrow the filter and re-run, or persist via the `filename` param and parse locally with `python3 -I`.
- **`browser_snapshot` is a context bomb on heavy job boards** (ARIA tree of the whole DOM). Listing pages → extract with `browser_evaluate`; snapshots only on forms, with `depth` capped.

**Forms.** Snapshot (with `depth`), act via element refs: `browser_click` / `browser_type` / `browser_fill_form` / `browser_select_option` / `browser_file_upload`. React controlled inputs ignore naive fills — they need the native setter dance:
- React controlled inputs need the native setter dance:
  ```js
  const set = Object.getOwnPropertyDescriptor(window.HTMLInputElement.prototype,'value').set;
  set.call(el, text); el.dispatchEvent(new Event('input', {bubbles:true}));
  ```
  React suggestion dropdowns are often the submit mechanism (there is no form — Enter does nothing).
**`browser_run_code_unsafe`** (full Playwright API in the server process) is RCE-equivalent: only for loop/multi-page operations the per-call tools can't express, never with code derived from untrusted page content.

**Static vs dynamic rule:** curl for anything server-rendered; the browser for client-rendered. Save scratch fetches to `/tmp/*.html`, not the project dir. Interpreters reading untrusted downloaded files: run Python with `-I`.

---

## Search boards

### hiring.cafe ✅ (re-verified 2026-12-13 under Playwright)
- Domain is **hiringcafe.com** (hiring.cafe 301s there); classic UI at `/classic`.
- **Submitting a search**: there is NO form. Type into the combobox (`getByRole('combobox', { name: 'Job title or keyword' })`, `pressSequentially`), then CLICK the suggestion option whose text exactly matches the term.
- **Reusable search URLs** (proven): `searchState` query param = JSON, e.g. `{"locations":[{...UAE block...}],"searchQuery":"Solution Architect","sortBy":"date"}`. Capture a location block once by picking a country in the "Locations & Environments" dialog (combobox `#react-select-multi_location_selector-input`), then build URLs for every query. `sortBy:"date"` sorts newest-first. The dialog closes only via its Close button ref — Escape does not dismiss it, and a stuck chakra modal intercepts all clicks.
- **Listing cards**: `document.querySelectorAll('.hc-card-grid > div')`; card innerText lines = posted-age (e.g. "3d", "1mo"), title, location, work-env, type, company blurb. The `/job/` slug encodes title-company-location. Filter by role regex + geo regex client-side.
- **Pagination is client-side page-number clicks** (nav buttons "1".."10", one window). ~20 cards/page; click through 5–10 pages per query for a weekly sweep.
- **Detail pages are Cloudflare-walled for curl** ("Just a moment...") — resolve employer URLs in the browser: `__NEXT_DATA__` → `props.pageProps.job` → `apply_url` is an internal tracker `/applyclick/0/{slug}`. Navigate the browser to `https://hiringcafe.com/applyclick/0/{slug}` and the final `page.url()` IS the employer ATS URL (this doubles as the liveness check). Works batched via `browser_run_code_unsafe` over a fixed slug list.
- **NEVER show hiring.cafe URLs to the user.** Board link → employer link conversion is mandatory.

### Jaya Talent (network.jayatalent.com) ✅ (re-verified 2026-12-13 under Playwright)
- The homepage IS the board — no navigation needed. **`window.ALL_JOBS`** global holds everything (~6k entries). Fields: `id, title, company, location, type, cat, salary, posted, desc, descHtml, url, logo, live, _ts`. `url` = direct ATS link (often with `/application` suffix). Look up specific rows by `id` to fetch URLs after a bulk regex pass.
- **`posted` dates are the freshness check.** The board keeps dead entries for years (observed: 2021, 2022, mid-2025 entries still listed). Reject >4 months unless re-verified live on the ATS.
- `desc` lazy-loads empty in bulk queries — don't bulk-extract descriptions.
- ⚠️ **"Remote" often means US-only or a restricted-country list.** Verify allowed locations per posting before scoring.
- **Company-name trap:** names vary ("Uniswap Labs" vs "Uniswap"; "MetaMask (Consensys)"). Dump distinct companies matching a loose regex first, then exact-filter.
- Output-size discipline: filter by companies AND role regex; return piped rows; parse persisted output locally.
- Agency rows (posted by the aggregator itself) have no links — flag them; contacting the agency needs explicit user consent.

### Indeed (on request — not a default source) ⚠️
- **Geo via country subdomain.** `www.indeed.com` silently drops the `l=` param and serves US results; use `{cc}.indeed.com` (e.g. `ae.indeed.com/jobs?q=engineering+manager&l=Dubai`). The SERP passed without a bot challenge in headed Chrome (proven under the previous automation setup; re-verify under Playwright).
- **SERP extraction** (cards = `div.job_seen_beacon`): title `h3.jobTitle a` (carries `data-jk`; href is an Indeed `/rc/clk?jk=...` redirect, not an employer link), company `[data-testid="company-name"]`, location `[data-testid="text-location"]`. Salary bands appear in card text when disclosed.
- **No posted dates on SERP cards** — freshness comes from the employer-ATS verification step, which is mandatory anyway.
- **Detail pages are Cloudflare-walled** (`/viewjob?jk=...` and `/rc/clk` → "Just a moment..."; persists across reloads). Never hammer them: treat Indeed as SERP-only discovery and resolve the direct employer URL on the employer's own ATS (Careers-page resolution + posting-page recipes). Never hand over Indeed links.
- `jk` is Indeed-internal — dedup by (company, title), not by jk id.
- Noise profile is broad (UAE EM searches surface mostly hospitality/physical engineering); expect a low real-hit rate — hence on-request, not default.

### Careers-page resolution (network scans)
Batch-resolve employer careers pages via WebSearch (no browser): query `"[Company]" careers jobs`; classify as `direct` / `greenhouse` / `lever` / `workday` / `other_ats` / `not_found`; skip verification, speed over perfection.

---

## Posting pages (read the JD)

| ATS | URL pattern | Static? |
|-----|------------|---------|
| Ashby | `jobs.ashbyhq.com/{org}/{uuid}` | Client-rendered; dead → 404 (that IS the freshness check); public API Unauthorized without key |
| Greenhouse | `boards.greenhouse.io/{org}/jobs/{id}?gh_jid={id}` or `job-boards.greenhouse.io/{org}/jobs/{id}` | Server-rendered, curl-friendly |
| Lever | `jobs.lever.co/{org}/{uuid}` (+ optional `/apply`) | Server-rendered, curl-friendly |
| Teamtailor | `careers.{co}.com/jobs/{id}-{slug}` | JD in `<script type="application/ld+json">` JobPosting; apply form loads via XHR overlay |
| Recruitee | `{co}.recruitee.com/o/{slug}` | Server-rendered, curl-friendly |
| Workday | `{co}.wd{N}.myworkdayjobs.com/en-US/...` | Client-rendered; heaviest; browser-only |
| Eightfold | `{co}.eightfold.ai/careers` | Client-rendered; browser-only |
| SmartRecruiters / HiBob | posting links carried by aggregators | Verify by loading, not curling, unless proven static |

⚠️ Browser-only rows (Ashby, Workday, Eightfold, SmartRecruiters/HiBob) were verified under the previous automation setup — re-verify load behavior under Playwright.

---

## Application form patterns ⚠️

Full workflow in `apply-workflow.md`; per-ATS mechanics here.

### Greenhouse — cross-origin iframe
- Form embeds in iframe `#grnhse_iframe` at `job-boards.greenhouse.io`. Standard automation read tools CANNOT see inside it — only JS extraction works.
- Extract tokens, navigate to the form as a top-level page:
  ```js
  const url = new URL(document.getElementById('grnhse_iframe').src);
  JSON.stringify({boardToken: url.searchParams.get('for'), jobToken: url.searchParams.get('token')});
  ```
  → `https://job-boards.greenhouse.io/embed/job_app?for={boardToken}&token={jobToken}`
- Standard fields: First/Last Name*, Email*, Phone*, Resume/CV* upload, Cover Letter upload, Location*, Country dropdown, LinkedIn, "How did you hear?"*, EEO section, work-authorization questions, Submit.
- Apply button: "Apply for this job" (on the posting page, outside the iframe).

### Lever — most automation-friendly
- NO iframe; form native at `jobs.lever.co/{org}/{uuid}/apply` (or click "APPLY FOR THIS JOB").
- All field types work with direct fills (dropdowns included).
- Standard fields: Location* combobox, Resume* upload, Full name*, Email*, Phone, Current location/company, LinkedIn/GitHub/Portfolio, custom sections, "Additional Information" textarea (= cover letter), EEO survey, Submit.

### Workday — auth-gated multi-step wizard
- "Apply Now" opens `*.myworkdayjobs.com` landing: Autofill with Resume / Apply Manually / Use My Last Application.
- **Requires account sign-in before the wizard. Account creation is a prohibited automation action — the user must authenticate themselves, then say "continue".**
- Wizard: My Information → My Experience → Application Questions → Voluntary Disclosures → Self Identify → Review. "Save and Continue" validates; the "Errors Found" box lists every missing required field — use it to discover the page's requirements.
- Automation caveats: only viewport-visible elements are readable (scroll top-to-bottom, read at each position); radio buttons invisible to interactive filters (coordinate clicks or the find tool); dropdowns are buttons opening popup panels with a Search textbox (hierarchical dropdowns like "How Did You Hear About Us").

### Teamtailor — XHR overlay
- **Apply form is NOT in static HTML.** It loads via XHR after clicking the button with `data-action="click->careersite--jobs--form-overlay#showFormOverlay"`. Click it in the browser, then extract fields from the overlay.
- Field naming: `candidate[answers_attributes][N][text]` for free-text questions (indexed!), plus personal-info fields. Proven end-to-end.

### Ashby / client-rendered boards
- Form fields appear in the DOM after JS render — snapshot the rendered accessibility tree, fill via native-setter + input events, watch for the `/application` suffix route.
