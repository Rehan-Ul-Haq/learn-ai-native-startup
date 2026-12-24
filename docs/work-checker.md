# The work-checker skill: check a step before you commit it

The **work-checker** is one of the academy's two skills (its source is in [`skills/work-checker/`](../skills/work-checker/)). It comes with your fork: Claude Code finds it in `.claude/skills/` and Codex in `.agents/skills/`, so there is nothing to install when you open your fork's folder ([Step 00, instruction 2](../step-00-readiness-check/README.md#build-it-with-claude-code-or-codex)). Before you commit a step, ask for a check in that step's session:

```text
Use the work-checker skill to check my step 18 before I commit.
```

From step 21, once your MCP connector is deployed and its `/mcp` URL is in the step's `NOTES.md`, the same prompt can also check it live. To check only that, for example right after a deploy, ask:

```text
Use the work-checker skill to check that my step 21 connector refuses anyone who hasn't signed in.
```

## What it does

It works in two halves, kept apart:

1. **Code checks the rules** (`scripts/check.py`, no AI inside, so the same folder always gives the same report). It finds:
   - **missing files**: every file the step's submission checklist names, in the step folder or in `venture/` (the screenshots, `eval-report.md`, `cost-report.md`, `CLEANUP.md`, the gate memos and so on), and in steps 52 to 54 the `exam/` and `work/` files;
   - **gaps in `NOTES.md`**: the "Done when" sentence first, your Gilsdorf grades out of 10, the practice record (`Practice:` and `Missed:` with each miss's domain), the defence link at the top of a milestone step, the production URL from step 26 and the three reflection lines ([the layout](notes-template.md));
   - **the decision log**: a row in `venture/docs/decision-log.md` that names the step and says who decided, and, as a lead for you to check, product code changed in the step before the log named it;
   - **secrets and real people**: API keys, Stripe keys, connection strings with a password, private keys, and email addresses and phone numbers (placeholders such as `owner@example.com` are fine), and files that must never be committed (`.env`, `.dev.vars`, `node_modules/`, `.wrangler/`, `.cloudflare/`, `dist/`);
   - **the product's rails** in `venture/product/` (from step 16): `cloudflare.config.ts` and no Wrangler, Zod 4, the test and typecheck scripts, no tool that takes a company or user ID, forced row-level security, no `BYPASSRLS` and the company set per transaction, from step 18 a saved key on every side effect, from step 21 MCP SDK v2 and `createMcpHandler` (never `McpAgent`), and from step 30 a cross-tenant test;
   - **whether it runs**: in Claude Code or Codex it runs `npm run typecheck` and `npm test` in `venture/product/` and reports what passed and what failed. It doesn't run the worker, an eval or a load test unless you ask, because those call a model and spend;
   - **whether your connector is safe from a stranger** (from step 21): it calls your `/mcp` URL without signing in. It must refuse the call (401), point to where to sign in, and refuse a made-up token; a connector that answers a stranger is a cross-tenant leak. It never signs in and never sends a key;
   - **the exam rules** (steps 52 to 54): no mock question copied into a file you wrote, and the mock folders unedited.
2. **Your AI reviews what code can't judge**: each item of the step's submission checklist against your files, whether the step's main decision is yours and came first where the step says so, whether evidence from real people is anonymized and honest, whether the product builds the decision you logged, where the company really comes from, and whether your tests really test what they claim. Every lead comes with a quote, the file and the line. It never judges your decision or suggests which option to pick.

It saves the code's report unedited as `step-check.md` in the step's folder (with a seal, so an edit shows), and your AI's review beside it as `step-check-review.md`. In the chat you get four short parts: **Passed**, **To look into**, **Your decisions** and **Ready to commit**. Commit the two files with the step if you like; they help a grader see what you checked.

## What it doesn't do

- **It doesn't fix your work.** It points to the file and the line; you fix it in your step's session.
- **It doesn't grade.** Only the rubric in [SUBMITTING, section 9](../SUBMITTING.md#9-how-each-step-is-graded) and the grader do. "Ready to commit" means it found nothing blocking, not that the step will pass, and a gate step (15, 27, 42 and 51) is tagged only once its evidence from real people is in.
- **It isn't proof.** A rule that holds in the code is not a product that is safe, and a file that exists is not an interview that happened. Your own tests, your cross-tenant suite and your real evidence are the proof; the checker only makes sure they are there.
- **It never commits, tags, pushes, deploys or spends.** You do those yourself, as always.

## Where to run it

| Where | What it can check |
| --- | --- |
| Claude Code (the **Code** tab of Claude Desktop) or Codex, in your fork (the usual place) | Everything, including the typecheck, the tests, git, the decision-log order and tags. Run `npm install` in `venture/product/` first if you haven't |
| The Claude chat tab, with the skill zip uploaded and files attached | Files, notes, secrets, people's details and rules only: no tests, git or tags. Use it only when you can't open your fork |

The first time in a session it runs its own self-test (51 planted mistakes and clean cases, each must pass); if the self-test fails, don't trust the report.
