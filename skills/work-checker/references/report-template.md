# Check of STEP before commit

Checked on DATE with the work-checker skill. Pass and fail come from the code's report, [`step-check.md`](step-check.md) (no AI in it, saved unedited). The leads in part 2 are your AI's reading: check each quote yourself before you act on it.

**Where it ran:** Claude Code or Codex in your fork, with `--run` / the chat tab, on attached files, without the tests and git checks.

## 1. What the code found

N exception(s). For each one, in the code's own words, then the likely cause:

- [ ] **"EXCEPTION, COPIED WORD FOR WORD"**. Likely because …; check … (`file`, line N).

## 2. Your AI's review: leads to check yourself

One line per Submission checklist item, in the README's order:

- [ ] **Item, in short.** Evidence found: "quote" (`file`, line N). / Evidence missing: what to look for. / Can't tell from the files: a screenshot, a video, a real conversation, the live product, something done in a client.

Then any other lead:

- [ ] **Short title.** What I noticed. Quote: "…" (`file`, line N). Check: …

## 3. Not checked

What needed checking and had no command: anything behind sign-in (each company's data, approvals and screens), the screenshots showing what the checklist asks, the defence video, real people's consent and raw notes (kept by you, never in Git), evals and load tests if they weren't run, the deployed secrets.

## 4. Your decisions

- [ ] Each thing only you can decide, with where to record it (a new dated row in `venture/docs/decision-log.md`, the step's document, or a question for your expert, your sponsor or your instructor).
