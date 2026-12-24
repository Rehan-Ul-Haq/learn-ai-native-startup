# The code half's commands

Run every command from anywhere inside the founder's fork (the script finds the fork's root itself, so a step folder or `venture/product/` is fine), with the path to `scripts/check.py` wherever this skill is installed. Add `--save FILE` to keep the report; a saved report ends with a seal, so a later `stepcheck` can tell if it was edited.

## stepcheck STEP [--run] [--live] [--url URL]

The check before a commit. It reads the step's README (its **Submission checklist**), the step folder, `venture/` and git, and reports in sections:

| Section | What it looks for |
| --- | --- |
| Files the checklist names | Every file or folder the checklist names in backticks (`cost-report.md`, `claude.png`, `venture/plugin/`, `work/booking.md` and so on), looked for at that path from the fork's root, in the step folder, then by name anywhere in the step folder or `venture/`. A line that offers another way ("if you chose …", "optional") makes its files optional |
| NOTES.md | It starts with the "Done when" sentence (a defence link may sit above it); Gilsdorf grades out of 10 where the checklist asks; the practice record (`Practice: 8 of 11 (...)`, steps 1 to 51) and a `Missed:` line naming domains when something was missed; a defence video link at the top on steps 6, 15, 24, 27, 35, 42 and 51; an https URL from step 26 where the checklist asks for production; the three reflection lines |
| The decision log | `venture/docs/decision-log.md` exists; in step 1 it has a dated decision; from step 2, where the checklist names it, a line that names this step, and a row for it marked as the founder's ("me") |
| Git | `.dev.vars`, `.env`, `node_modules/`, `.wrangler/`, `.cloudflare/` or `dist/` tracked anywhere; a lockfile beside each `package.json` in `venture/`; a lead if `venture/product/` changed before the decision log named this step (since the last step's tag); the `step-NN-done` tag; files in the step folder or `venture/` not committed yet |
| Secrets | Anthropic, OpenAI, Stripe and GitHub keys, webhook secrets, private keys, Cloudflare tokens, Postgres connection strings with a password, and secrets assigned in code or config, in the step folder and `venture/`. Placeholders (`<...>`, `your-...`) are ignored |
| Real people's details | Email addresses and phone numbers in documents and data files (Markdown, CSV, text, JSON, YAML) in the step folder and `venture/`. Placeholders (`@example.com`, role addresses such as `owner@…`) are ignored |
| The product's stack and rails (from step 16) | From `AGENTS.md`, in `venture/product/`: a `package.json` with `test` and `typecheck` scripts; no `wrangler.jsonc` or `wrangler` dependency, and no deploy with wrangler; a `cloudflare.config.ts` with `compatibilityDate` and no `nodejs_compat`; Zod 4; no module-level collection written to; no company or user ID in a tool's input. From step 18 (or once there are migrations): `FORCE ROW LEVEL SECURITY`, no `BYPASSRLS`, `set_config`; an idempotency key or `api.memo()`; no model key in a test. From step 21: MCP SDK v2, never `McpAgent`, and `createMcpHandler`. From step 30: a cross-tenant test file |
| Typecheck and tests (`--run`, from step 16) | In `venture/product/` (and any other `package.json` there) with `node_modules`: `npm run typecheck` and `npm test -- --run`, each with its exit code and what it said. Evals and load tests are never run: they spend. Not available in the chat tab |
| Exam rules | No Mock A or Mock B question copied into a file the founder wrote (code compares the text; you never read the mocks); in step 54, `mock-a/` and `mock-b/` unedited |
| The live connector (`--live`, from step 21) | Calls the `/mcp` URL from `NOTES.md` (or `--url`) with a `tools/list` request in the 2026-07-28 shape, without signing in, one try, 20-second timeout, no secret sent: it must not list tools, must answer 401 with `WWW-Authenticate: Bearer resource_metadata="…"`, that metadata must name `authorization_servers`, and the token `not-a-real-token` must be refused. Anything behind sign-in is not tested: the founder's screenshots and cross-tenant suite cover it |
| Saved checker reports | Any report in the step folder edited after it was saved |

The rule checks read the text, not its meaning: a hit is a lead. A module-level `Map` that only holds constants, an ID field in a queue envelope rather than a tool's input, or the founder's own email in their notes is fine once the founder has looked. Comments are ignored.

## rules [STEP]

Only the product's stack and rails above, in `venture/product/`.

## secrets FOLDER

Only the secret scan, for any folder (for example the whole fork before the first push).

## people FOLDER

Only the scan for email addresses and phone numbers, for any folder (for example `venture/evidence/` after a week of interviews).

## selftest

Builds a tiny fork in a temporary folder with planted mistakes (no "Done when" sentence, no Gilsdorf grade, no defence link, no decision for the step, a real-looking email and phone number in an interview, a company ID in a tool's input, `McpAgent`, Zod 3, a wrangler config, RLS not forced, a connection string, a committed `.env`, an edited report, a copied mock question, an edited mock folder, failing tests, an open connector and more) and shows each one is caught, with fake secrets and contact details built at run time. Run it the first time the skill is used in a conversation.
