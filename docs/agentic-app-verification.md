# Agentic Application Verification: Four Levels and an Evidence Package

*How you prove that a product your AI co-founder helped you build actually works for a paying customer: not only that its code compiles and its evals pass, but that the running product behaves right and gives answers a professional in your field would sign. You build this in [step 34](../step-34-every-client-every-release/) and keep it current with every release after it.*

> [!NOTE]
> **Where this idea comes from.** The four levels below come from a practitioner who builds agentic apps for clients and shared them with the Panaversity team in December 2026. It is one practitioner's view, not an industry standard or a named method you will find elsewhere. Some people call the whole set-up an "agentic application verification harness". In this academy it is simply part of harness engineering: the checks you build around an agent so that you can trust what it built. It doesn't change your stack or your product.

## The four levels

Most AI coding work stops at the first two levels. The last two are what let you tell a customer "it works" and show why.

| Level | What it tells you | In this academy |
| --- | --- | --- |
| **1. Source code** | How the product is built | The typecheck, your architecture rules and their check, `ksor build`, your own review of the diff |
| **2. Automated tests** | Whether the assertions you wrote in advance pass | Vitest, the cross-tenant tests, and the connector eval set in CI (step 34) |
| **3. The running product in a browser** | How the real product behaves for a real user | An agent drives a real browser against your deployed connector, screens and web app, and reports what it saw |
| **4. Domain verification** | Whether the product gives the right business outcome | Its answers compared with a **business oracle**: answers your domain expert worked out, or that you checked against a primary source |

Each level catches what the others miss. An eval can pass because the model chose the right tool, while the screen it opened shows last month's total. A screen can look perfect while the number on it is wrong. Only level 4 asks the customer's question: is the answer right?

## Level 3: the running product in a browser

At level 3 your AI gets "hands and eyes": it opens a real browser, uses the product the way a customer would, and reads what is on the screen, the console errors and the network calls. Pick one driver and record why in your decision log: **Claude in Chrome** or the browser built into the Claude app (for example on claude.ai with your connector), **[Chrome DevTools for agents](https://github.com/ChromeDevTools/chrome-devtools-mcp)** (an MCP server that drives Chrome through the [Chrome DevTools Protocol](https://chromedevtools.github.io/devtools-protocol/), CDP), or a **[Playwright](https://playwright.dev/docs/intro)** script you keep and re-run against your own web app.

The browser signs in only as your made-up test companies, never with a customer's data, and the agent never types a password: you sign in and let it carry on. It records what it saw (the figures on each screen, any console error, a screenshot) rather than a judgement like "looks good".

## Level 4: the business oracle

An **oracle** is a trusted source of the right answer. For your product it is a short list of customer questions about your test company's data, each with an answer worked out **another way**: by your domain expert, or by you from a primary source (the law, a regulator's guidance, a professional standard, official docs) and a spreadsheet of the test data. It must never come from your product's code, or the check only proves that the code agrees with itself. If you have no human expert yet, follow [Interview AI as your domain expert](one-person-unicorn.md#no-human-expert-yet-interview-ai-as-your-domain-expert): verify each answer against a primary source and record it as "AI expert, verified against [source]".

Include at least one money total, one ranking or "top N", one date edge (a month-end or a time zone), one empty result, one answer where your domain rules say "refuse or escalate", and one request about another company. Decide the rule for a match before you run it (money exact to the cent, for example). Choosing the cases and the rule is your decision: your co-founder may suggest cases, but you decide which ones a paying customer depends on.

## The evidence package

The evidence package is what gives you, an investor, a grader or a customer's buyer grounds to trust your AI's work. It is one file, `venture/product/docs/VERIFICATION.md`, plus the files it points to (`verification/oracle.md` and the browser's screenshots in `verification/browser/`, beside it):

```markdown
# Verification: <product>, <date>, commit <short hash>

| Level | What ran | Result | Evidence |
| --- | --- | --- | --- |
| 1. Source code | typecheck, architecture check, ksor build | pass | CI run <link> |
| 2. Automated tests | Vitest incl. cross-tenant, 40 connector evals | pass, 38 of 40 | CI run, eval report |
| 3. Browser | Claude in Chrome on claude.ai and the web app, as two test companies | 1 mismatch, fixed | verification/browser/*.png |
| 4. Domain | 12 oracle cases from my expert, money exact to the cent | 12 of 12 | verification/oracle.md |

## What failed and what I changed
## What this does not prove
```

Write failures down rather than hiding them: a level that found a bug is doing its job. Say honestly what you did not check. The evidence package is evidence, not a guarantee, and anything a customer relies on still needs a qualified professional's sign-off.

## Build it

The prompt is in [step 34, instruction 6](../step-34-every-client-every-release/README.md#build-it-with-claude-code-or-codex). After step 34, update `VERIFICATION.md` for every production release, and show it on Demo Day as part of your proof.
