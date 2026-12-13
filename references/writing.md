# Writing frameworks — tailored resumes + cover letters

Both share one constitution: **never fabricate**. Only information directly supported by the resume or work-history profile. If a detail is ambiguous, omit or write cautiously.

## Tailored resume

**Analyze before writing:**
1. **Level match**: IC role → hands-on execution, technical depth. Manager roles → program ownership, team management, operational excellence. Executive → strategy, scope, cross-functional leadership.
2. **Requirement mapping**: for each job requirement, find the strongest evidence — direct experience, analogous experience, or transferable skills.
3. **Gap identification**: no clear match → find adjacent experience that demonstrates capability. Do NOT fabricate.
4. **Keyword alignment**: mirror the posting's language where authentic.
5. **Narrative**: the 2–3 sentence story of why this person is the obvious choice.

**Structure:** header unchanged; summary 2–3 sentences positioned for THIS role; all roles kept (gaps look suspicious — don't remove), bullets rewritten/reordered/emphasized; skills reorganized to lead with what the job asks; education unchanged.

**Bullet principles:** lead each role with the most relevant bullets; each = what you did → how → impact; strong action verbs; quantified impact from the profile; start every bullet with an action verb, one idea each.

**Writing rules (target Flesch score > 90):**
- Short sentences, plain words. One idea per sentence; split any "and"-joined unrelated clauses.
- **No em dashes** — commas, periods, colons, semicolons, or parentheses.
- No preamble clauses ("Leveraging deep expertise in X, led...") → just "Led...".
- No stacked adjectives ("cross-functional, data-driven, customer-centric") → pick one.
- No filler: "demonstrating ability to", "showcasing expertise in", "with a track record of", "spanning", "leveraging", "utilizing".
- No compound-noun piles ("AI-driven product opportunity identification and execution") — say what you did.
- Summary sentences under 20 words each; no sentence lists more than 2 things.

**Strict accuracy rules:**
- Only facts stated in the resume/profile. Never assume business model, revenue type, company stage unless stated. Never infer scope beyond what's written (no "P&L ownership" when the resume says "revenue targets"). Never add responsibilities, skills, or partnerships the candidate didn't mention. Reframe only what IS there.

**Mandatory critique pass before presenting** — go sentence by sentence:
1. Is this sentence doing too much? Split multi-clause sentences.
2. Would a real person say this? If it sounds like a LinkedIn post, rewrite it.
3. Any filler? Cut phrases that add no information.
4. Stacked buzzwords → pick the one that matters + give a concrete example.
5. Any bullet over 2 lines is doing too much — split it. Kill gerund tails ("...delivering X while maintaining Y" → two sentences).
6. Test: re-read summary + first 3 bullets aloud; any sentence taking more than one breath is too long.

**Output:** save to `DATA_DIR/jobs/{company-slug}-{date}/resume.md`; present with key changes + the narrative; iterate on tone/emphasis/length on request. **Update `profile.md` every time the user corrects a factual detail** — prevents repeat mistakes. If no profile exists, present every assumption made and wait for verification before finalizing.

## Cover letter

**Voice:** a seasoned professional explaining their value to a respected colleague over coffee. Confident but approachable. Mix short, direct statements with more detailed explanations; never repeat sentence patterns.

**Structure:** "Dear Hiring Manager," → opening (1–2 sentences connecting your experience to their specific need) → evidence (2 paragraphs; 2–3 concrete achievements with measurable results, connected to the employer's specific challenges, not just generic requirements) → closing (2–3 sentences, mutual benefit, sounds like the end of a real conversation) → "Regards, [Name]". Total 250–350 words, varied paragraph lengths.

**Punctuation: hyphens (-) only — never em dashes.** Check every punctuation mark in the QC pass.

**Banned phrases:** "that I observe are in line with"; "living and breathing [concept]"; "aligns perfectly/seamlessly with"; "adopting" + "processes"; "I am excited about the opportunity"; any sentence >25 words without natural breaks; consecutive sentences starting with the same structure; abstract claims without concrete examples; business-template phrases.

**Natural alternatives:**
- "My experience with [skill] directly relates to your need for..."
- "At [Company], I led initiatives that increased [metric] by [percentage] - similar to what your team needs for..."
- "The challenges you're facing with [issue] remind me of when I successfully..."

**Honesty locks (all mandatory):**
- Never extend a project/role's duration beyond the resume.
- Present tense only for roles whose end date is "Present"; everything else past tense.
- Never inflate seniority, scope, or impact.
- **Company-attribution lock**: every sentence naming a company must have its metric/action verified under THAT company's role in the resume — never merge metrics from different employers in one sentence.
- No temporal connectors ("earlier", "later") unless chronology is verified against resume dates.

**Mandatory QC (line by line):** read each sentence aloud for natural flow; verify punctuation (no em dashes); break any sentence >20 words; rewrite jargon; check consecutive-sentence openers; confirm every achievement connects to an employer need; verify titles/companies/dates/status match the resume exactly; final honesty check — no lies, everything supported.

**When to attach at all** (policy from preferences): skip optional letters at high-volume big-company ATS funnels; attach for human-read boards at mid-size companies, presales/SA roles (the letter is a writing sample), or when the application needs a career pivot explained. **Follow the user's own style preferences if recorded** (e.g. some users ban hyphens entirely in mail — check preferences before drafting email-style content).
