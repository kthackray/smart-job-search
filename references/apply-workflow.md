# Apply workflow — application data, form filling, submit confirmation

Per-ATS form mechanics live in `site-recipes.md` (§ Application form patterns). This file is the workflow and the data contract.

## Core principles

- **Ask once, fill once.** One consolidated approval before filling; never per-field interruptions. The only other interaction is the final submit confirmation.
- **The user confirms before anything is submitted.** No auto-submit, ever. Explicit confirmation at the review step.
- **Account creation is a prohibited automation action.** If an ATS requires sign-in (Workday), the user authenticates, then says "continue".
- **File uploads are manual.** Automation can't upload PDF/DOCX reliably — give the user the exact file path during the approval step so they upload while reviewing.
- EEO / voluntary disclosures default to the decline option ("Decline to self-identify" / "I don't wish to answer") unless the user's application data says otherwise.

## Step 1 — Determine target

Accept a job URL, "last" (most recent job folder in `DATA_DIR/jobs/`), or "current" (the active tab). Load the job folder's `posting.md`, `resume.md`, `cover-letter.md` if they exist. Report: `Applying to [Role] at [Company].`

## Step 2 — Application data (build once, reuse forever)

If `DATA_DIR/application-data.md` exists, load it. Otherwise create it from the resume + user confirmation, and save:

```markdown
# Application Data

## Personal Information
- First Name / Last Name / Email / Phone / City / Country

## Online Profiles
- LinkedIn / GitHub / Portfolio

## Standard Answers
- How did you hear about us: Job Board
- Previously worked at this company: No
- Work authorization: [from user]
- Requires visa sponsorship: [from user]

## EEO / Voluntary Disclosures
- Gender / Race-Ethnicity / Veteran status / Disability: Decline options

## Custom Answers
- [cached answers to unusual questions, reused on future applications]
```

## Step 3 — Scout the form

Navigate per `site-recipes.md` (ATS-specific navigation: Greenhouse iframe-token workaround, Lever `/apply`, Workday apply-manually, Teamtailor overlay click). Scan the entire form READ-ONLY first: every field's label, type, required-ness, and whether there are resume/cover-letter upload fields — those decide whether materials must be generated in Step 4.

## Step 4 — Generate missing materials

- **Tailored resume: always.** If `resume.md` doesn't exist in the job folder, run the resume framework (`writing.md`) inline; present for quick review before continuing.
- **Cover letter: only if the form requires one** (upload field or "Additional Information" textarea). Run the letter framework if missing. If the form has no letter field, skip generation entirely.

Report: `Prepared for [Role] at [Company]: tailored resume [generated / existed]; cover letter [generated / existed / not required].`

Save the tailored CV to `CVs/` and any cover letter to `Letters/` (project root; filename `{company-slug}-{role-slug}-{yyyymmdd}`) — note the filename so it goes into the history row's `cv_used`.

## Step 5 — Propose answers (single consolidated summary)

For every field, in priority order:
1. `application-data.md` match (Field Matching Reference below)
2. Reasonable defaults: legal name = first+last name; electronic signature = full name; arbitration/terms/acknowledgments/AI-consent = Accept (note to user); contract/temp questions = No unless data says otherwise
3. Cached "Custom Answers"
4. Best guess from field label + job context
5. "Cannot determine" — only for truly ambiguous required fields → these go to "Needs your input"

Present one summary: auto-filled fields, proposed answers, needs-input items, manual-upload paths. After approval, **cache any new answers** under Custom Answers for future applications.

## Step 6 — Fill

Fill everything in one pass after approval. Multi-page wizards: fill page → "Save and Continue" → read validation errors → fix → advance → scan new page → repeat to Review.

**Field Matching Reference** (fuzzy, case-insensitive):

| Label pattern | Source | Notes |
|---------------|--------|-------|
| first/last/full name | Personal | full = first + last |
| email / phone | Personal | |
| city / location / current location | Personal | may be a combobox |
| country | Personal | dropdown |
| linkedin / github / portfolio / website | Profiles | |
| resume / cv | file upload | give user the path |
| cover letter | file upload or textarea | textarea = paste text |
| how did you hear | StandardAnswers | dropdown, "Job Board" default |
| previously worked | StandardAnswers | No |
| authorized to work / sponsorship | StandardAnswers | from user's data |
| gender / race / ethnicity / veteran / disability | EEO | decline option |
| unrecognized + required | ask | optional → skip |

Unrecognized required fields → ask the user; cache the answer in Custom Answers.

## Step 7 — Review & submit

On the review page (or after a single-page form is filled): screenshot, verify, **ask for explicit confirmation**, only then submit — with the user present. If the user decides not to submit, stop cleanly.

## Step 8 — Log

Create `DATA_DIR/jobs/{company-slug}-{date}/applied.md`:

```markdown
# Application Log
- **Date**: YYYY-MM-DD
- **ATS**: Greenhouse / Lever / Workday / Teamtailor / Ashby / ...
- **Status**: Submitted / Draft (not submitted)
- **Notes**: [assessments triggered (e.g. TestGorilla — advise taking it fresh), answers cached, anything notable]
```

Update the job's row in `job-history.csv` (status, applied_date, stage, cv_used, date_updated) via the Python csv module.

## Post-submit

Watch for assessment invitations (TestGorilla, HackerRank, CodeSignal) and tell the user promptly — advise taking them fresh, in one sitting.
