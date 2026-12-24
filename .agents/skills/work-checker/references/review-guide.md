# The AI half: what to review

Work through the parts that fit the step, after the code half has run. For every finding, give the **quote**, the **file and line**, and **what the founder should check**. Write likely causes as guesses ("Likely because…; check…"). Read the rules from the step's README and `AGENTS.md` every time (Real people and evidence, Who decides, The build method, Multi-tenancy), never from memory.

## Always

- **Each code exception.** Open the file and line and say what you see. A hit can be a false alarm (a constant `Map`, an ID field in a queue envelope rather than a tool's input, the founder's own email in `venture/CLAUDE.md`): say which it looks like, and leave the call to the founder.
- **The Submission checklist, item by item.** For each item, find the evidence in the files and quote it: a row of the decision log, a line of an interview file, a test name, a section of `spec.md` or `docs/architecture.md`, a migration, a number in a report. Mark it *evidence found*, *evidence missing* or *can't tell from the files*. Never tick it for the founder.
- **NOTES.md in the founder's own words.** The "Done when" sentence, what they did, their Gilsdorf grades with the evidence for each, what they would do differently, and the reflection. Flag text that reads as pasted from the AI, quoting it.

## The step's main decision (every step from 1)

- The decision log has this step's main decision, with the options weighed, **who decided** (me, an academy rail, a default kept, or the co-founder's suggestion accepted), why, the evidence and what would change it. Quote the row.
- Where the step says the decision comes first (before the build or the drafting), check the order: the code's lead on whether the decision was logged before the product code, and the dates. Where it comes after the evidence, check it cites that evidence.
- The work builds the decision the founder logged, not a different one. Quote the line or section that implements it, or say you can't find it.
- Never say whether the choice was right. If it seems to break a rail, name the rail and quote both.

## Real people and evidence (from step 11)

- Interview notes, pilot reports and payments are anonymized: roles, never names, emails, phones or company names a stranger could look up. Quote anything that could identify a person, file and line, without repeating more of it than needed.
- Evidence must be real. Flag what looks invented or too tidy: interviews with identical wording, a pilot with no dates, a sponsor with no role, a payment with no record. Say what to check; never accuse.
- A gate step (15, 27, 42, 51) argues its verdict from the evidence: quote the evidence the verdict rests on. An honest pivot, adjust, go back or park passes; a "go" with no evidence doesn't.
- The domain rules a customer relies on are signed by a qualified person (or, with no human expert yet, marked "AI expert, verified against [source]"). Quote the sign-off or say it's missing.

## The product (from step 16)

- **Where the company comes from.** Trace one request from the sign-in (or a verified webhook, or a schedule) to a tool call or a door command. The company comes from the signed-in user or the assignment, never from tool input, a document or the model. Quote where it is set.
- **The database.** Every business table carries the company with row-level security **forced** (`USING` and `WITH CHECK`), the company set per transaction. Quote one policy, and list any table without one.
- **The governed door (DSoR, from step 18).** Tools never write the customer's records directly: every action goes through the door, which records the decision before answering and an intent record before any side effect. Quote the door call, and flag any write that skips it.
- **Side effects.** Each one is replay-safe with a key saved (`api.memo()`) before the outside call, and an approval waits through a signed, expiring link. Quote the key and the approval check.
- **The expert's rules (KSoR).** Only documents `ksor build` admitted reach the worker, and each decision names the rule document and version. Quote one.
- **Both faces, one core.** The standalone worker and the MCP connector use the same tool layer and the same tenant module. Flag a second copy of a tool.

## Tests and evals

- The cross-tenant suite (from step 30, built into the customer door from step 20) acts as another company and expects a refusal or nothing back. Quote one test's arrange and assert lines. Flag a "cross-tenant" test that only checks the happy path.
- Tests run from recorded model answers, with no key. Flag a test that needs a real key or calls a real model.
- Golden sets and Promptfoo reports: the cases' answers are the expert's, and a judge was checked against the expert before it was trusted. Quote the agreement figure or say it's missing.
- Tests that pass because they test nothing: empty bodies, `expect(true)`, mocks of the thing under test, skipped tests.

## Steps 52 to 54

- Work marked "without AI" in the checklist: you can't tell how it was written; say so, and don't judge it.
- Every score matches `sittings.md` or `readiness.md`: compare the numbers and quote both.
- The readiness gate in `work/booking.md` was committed before Mock B was sat: say what the code's commit list shows.
- Never open the mocks or the answers to check anything.

## Write-up rules

- Quotes are word for word, with file and line. If you can't find the words, it's a question.
- No grade, no "this will pass", no fixes. Leads, quotes and questions only.
