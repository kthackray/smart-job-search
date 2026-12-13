# Site Recipes — source mining + ATS form mechanics

Verified techniques from live crawls and applications (Nov–Dec 2026). Browser = cmux-cua MCP driving an automation Chrome over CDP. Everything here executed successfully at least once unless marked ⚠️ unverified.

## Browser mechanics (read first)

**The automation Chrome.** Launched with a persistent profile dir and a CDP debug port (e.g. `--remote-debugging-port=9222`). Find the main pid: `ps aux | grep user-data-dir` (main browser process = lowest pid). All tabs live under one window — get its id from `list_windows`.

**cmux session.** Declare a session id once per run via `start_session` (any stable id; concurrent runs each use their own). It expires after idle ("session ... has ended; tool call rejected") — revive by re-calling `start_session` with the same id (idempotent).

**The `page` tool** requires `pid` + `window_id` (+ `cdp_port` if non-default), and `target_url_contains` to pick the right tab. If the needed tab doesn't exist: create one via `curl http://127.0.0.1:{port}/json/new?url=...` — but **navigation via `/json/new?url=` does NOT work** on recent Chrome (tab stays about:blank). Navigate instead via the page tool: `window.location.href = '...'`. Close duplicate about:blank tabs first via `/json/close/{full-tab-id}` so `target_url_contains` is unique.

**execute_javascript discipline:**
- Always wrap in an IIFE: `(() => { ... })()`. Bare `const x = ...` collides across calls ("Identifier 'x' has already been declared").
- Return compact strings, not fat JSON. Broad dumps blow output limits (a 290KB return got persisted to a file) → escalate: narrow the filter and re-run, then parse the persisted-output file locally with `python3 -I`.
- React controlled inputs need the native setter dance:
  ```js
  const set = Object.getOwnPropertyDescriptor(window.HTMLInputElement.prototype,'value').set;
  set.call(el, text); el.dispatchEvent(new Event('input', {bubbles:true}));
  ```
  React suggestion dropdowns are often the submit mechanism (there is no form — Enter does nothing).
- **Never attempt raw CDP websocket scripts** (a Python `websocket` module may not exist on the host). All CDP goes through the cmux page tool.
- Interpreters reading untrusted downloaded files: run Python with `-I`.

**Static vs dynamic rule:** curl for anything server-rendered; automation browser for client-rendered. Save scratch fetches to `/tmp/*.html`, not the project dir. Never `get_page_text`/full innerText on listing pages — structured extraction only, context-bomb discipline.

---

## Search boards

### hiring.cafe
- Search UI: `https://hiring.cafe/classic`. Input: `input[placeholder="Job title or keyword"]`.
- **There is NO form.** Enter-keydown is a no-op. Submit by CLICKING the suggestion-dropdown item whose text exactly matches the term (React dropdown).
- Post-search URL pattern: `/classic?searchState=` + `encodeURIComponent(JSON.stringify({searchQuery: "..."}))`.
- Listing extraction: anchors `a[href*="/job/"]`, walk ~6 parent levels for the card text (title + company + location + salary), filter by title regex client-side.
- **Detail pages are client-rendered**: curl gets a ~5KB shell with no `__NEXT_DATA__`. Resolve the employer apply URL in the automation browser:
  ```js
  JSON.parse(document.getElementById('__NEXT_DATA__').textContent).props.pageProps.job.apply_url
  ```
  (also `job.job_information.title` for sanity).
- **NEVER show hiring.cafe URLs to the user.** Board link → employer link conversion is mandatory.

### Jaya Talent (network.jayatalent.com)
- The homepage IS the board — no navigation needed. **`window.ALL_JOBS`** global holds everything (~6k entries). Fields: `id, title, company, location, type, cat, salary, posted, desc, descHtml, url, logo, live, _ts`. `url` = direct ATS link (often with `/application` suffix).
- **`posted` dates are the freshness check.** The board keeps dead entries for years (observed: 2021, 2022, mid-2025 entries still listed). Reject >4 months unless re-verified live on the ATS.
- `desc` lazy-loads empty in bulk queries — don't bulk-extract descriptions.
- ⚠️ **"Remote" often means US-only or a restricted-country list.** Verify allowed locations per posting before scoring.
- **Company-name trap:** names vary ("Uniswap Labs" vs "Uniswap"; "MetaMask (Consensys)"). Dump distinct companies matching a loose regex first, then exact-filter.
- Output-size discipline: filter by companies AND role regex; return piped rows; parse persisted output locally.
- Agency rows (posted by the aggregator itself) have no links — flag them; contacting the agency needs explicit user consent.

### Indeed (on request — not a default source)
- **Geo via country subdomain.** `www.indeed.com` silently drops the `l=` param and serves US results; use `{cc}.indeed.com` (e.g. `ae.indeed.com/jobs?q=engineering+manager&l=Dubai`). The SERP passes without a bot challenge in the automation browser.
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

---

## Application form patterns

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
