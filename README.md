# smart-job-search

A [Claude Code](https://claude.com/claude-code) skill that runs an end-to-end job-search campaign: source mining, fit scoring against personal criteria, comp-floor economics, posted-date freshness verification, direct-employer links only, tailored resumes, cover letters, and application-form filling.

**Ships empty of personal data.** All candidate-specific criteria — target roles, comp floors, right-to-work map, must-haves, dealbreakers — live in the user's own data directory (`DATA_DIR`, default `.smart-job-search/` in the project root). The engine contains none, so it's shareable as-is. On first run the skill interviews the user and writes `preferences.md`; every later run reads it instead of re-asking.

## Install (2 commands, then restart)

Run these in a terminal:

```bash
# 1. Copy the skill into Claude Code's skills folder
git clone https://github.com/kthackray/smart-job-search.git ~/.claude/skills/smart-job-search

# 2. Add the browser engine the crawling recipes use
claude mcp add -s user playwright -- npx @playwright/mcp@latest --browser chrome
```

Then **restart Claude Code** (browser servers load at startup) and just ask it: "search jobs", "run a daily sweep", "evaluate this posting", "tailor a resume", or "fill this application".

Needs: [Git](https://git-scm.com), Node.js 18+, Google Chrome, and Python 3 (history writes run `python3 -I`).

## What it does

| Workflow | Step |
|---|---|
| **A. Search sweep** | Sweep boards (hiring.cafe + Jaya Talent by default, Indeed on request), dedup vs history, freshness-audit every link, score fit, log rows, present tiered tables with direct employer URLs |
| **B. Posting deep-dive** | Full JD → `jobs/{company}-{date}/posting.md`, comp analysis vs floors, fit verdict, apply strategy |
| **C. Tailored resume** | Reframe only what's documented, never invent; saved to `CVs/` |
| **D. Cover letter** | Human voice, every claim anchored in the resume; saved to `Letters/` |
| **E. Application** | Scout form → propose answers once → fill → the user confirms and submits |

## Files

| Path | Purpose |
|---|---|
| `SKILL.md` | Entry point: config resolution, workflows A–E, hard rules |
| `references/rules.md` | Fit scoring, comp floors, freshness, geo/right-to-work, history schema, pitfalls ledger |
| `references/site-recipes.md` | Per-site crawl recipes + automation-browser mechanics |
| `references/writing.md` | Resume tailoring + cover letter frameworks |
| `references/apply-workflow.md` | Application data contract, field matching, form filling |
| `scripts/job-history.py` | Helper CLI for the 29-column `job-history.csv` (`list`/`get`/`upsert`/`stats`) |

## Design principles

- **Verify before the user clicks** — boards keep dead entries for months; the freshness audit is not optional
- **Direct employer URLs only** — board/search links are never shown to the user
- **The user confirms before anything is submitted** — no auto-apply, ever
- **One history row per job req**, written only via the Python csv module (RFC-4180-safe), full lifecycle as columns
- **Learn from feedback** — recurring corrections update `preferences.md`, not the engine

## License

Apache 2.0
