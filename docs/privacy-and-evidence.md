# Privacy and Evidence

From step 11 on, this academy asks you to work with real people: interviewees, prototype testers, pilot customers and their staff. Their trust is the most valuable thing your company has, and your fork is public (a private copy, as [SUBMITTING](../SUBMITTING.md#1-fork-the-repository) allows, can still be read by collaborators and made public later). This page sets the rules for what you may keep, where, and how you prove your evidence is real without exposing anyone. Every step that touches real people links here, and breaking these rules fails the step.

## The four rules

1. **No real person's personal details in Git.** No names, emails, phone numbers, addresses, social profiles, photos, voice or anything else that identifies a person. That includes interviewees, testers, pilot users, sponsors, reviewers and your expert (refer to them by role).
2. **No customer's data in Git.** A customer's records, documents, bank lines, invoices, messages and outputs stay in production. Tests use synthetic data and recorded model answers.
3. **No company name without written permission.** Refer to customers and prospects by segment and size band ("an independent retailer, three shops") unless they agreed in writing to be named.
4. **Never invent evidence.** A fabricated interview, user, letter of intent, pilot or payment fails the step outright. An honest "we couldn't reach ten people" with five real interviews passes, with the reason stated.

## What goes where

| What | In Git (your fork) | Outside Git (a private place only you can open) |
| --- | --- | --- |
| Interview notes | Anonymized notes: interview ID, role, segment, size band, date, short quotes | Raw notes, recordings, the name and contact of each person |
| Outreach | Templates, the anonymized tracker (IDs, segment, status) | The outreach list with names and contact details |
| Prototype sessions | What each person did, anonymized | Recordings, raw notes |
| Pilot agreements and contracts of success | Redacted copies (names, signatures and contact details removed) | The signed originals |
| Pilot and production data | Nothing; aggregated reports only | Production database, under row-level security |
| Feedback | Anonymized weekly syntheses | The intake records, in production |
| Invoices and payments | Redacted invoices as evidence | Originals, bank and processor records |
| Model provider and cloud bills | Totals you reconcile against | The bills themselves |
| Case study | Only after the client approves it in writing (redacted approval committed) | The approval's original |

Keep the private place simple and secure: an encrypted folder or a private drive with two-factor sign-in, shared only with your partner. Never inside the repo folder, where your AI or a mistaken commit could pick it up.

## Consent

Before every interview, prototype session or pilot conversation, say who you are, why you are asking, how notes are kept (anonymized, raw notes private), that they can stop at any time, and ask before recording. Step 11 has you write the script (`venture/docs/discovery/consent.md`). Record in your tracker that consent was given, never the person's details.

Follow the data-protection law where you and the people you talk to live. If your country, or theirs, has rules on unsolicited messages, recording calls or storing personal data, they apply here.

## How you prove evidence is real without exposing anyone

- Your anonymized notes, the tracker and the syntheses show the pattern of your evidence.
- A grader may ask, on a private call, to see one interview's consent and raw notes, or one pilot's signed original. Keep them so you can.
- Dates in Git (your commits) show when evidence arrived; targets committed before results (step 25's `metrics.md`) show you didn't move them.
- Redacted agreements and invoices show commitments without exposing the people.

## Working with Claude Code (or Codex)

- Paste only anonymized notes into your AI. If you paste raw notes by mistake, ask it to anonymize them before anything is written to a file, and check the result yourself.
- Prompts in this academy that touch real people remind your AI of these rules. Your company's `CLAUDE.md` (which Codex reaches through `venture/AGENTS.md`) repeats them from step 1, so every session starts with them.
- A second AI reviewer may see your anonymized evidence and synthetic test data. Never give it raw notes, customer data or keys.
- From step 31 you have a `privacy-check` script in `venture/toolkit/` that runs OpenAI Privacy Filter on your computer over the files you are about to commit. Use it as a second check, never instead of reading your diff: it misses some names, especially in languages and scripts other than English, and it marks some business names as people.

## If something slips into Git

1. Remove it from the files and commit.
2. The old commit still exists, and a public fork may already have been copied. Ask in an issue (without repeating the detail) how to remove it from history, or rewrite your fork's history if you know how, and tell the person affected if their details were exposed.
3. Write what happened and what you changed in the step's `NOTES.md`.

---

[Back to the academy README](../README.md)
