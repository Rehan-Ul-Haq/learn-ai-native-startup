Done when: my standalone worker can call its tool and answer within the limits I set, which are 5 turns or 5 cents, whichever comes first. I can show one real run with its trace, and tests that prove it stops at the turn limit without needing a key. I can explain in my own words how it works and what it won't do on its own.

Route: Fast track, on my own
Hours: total 3

# Step 02 notes: How AI Workers Work

## What I did

We built a small worker in `venture/toolkit/tiny-worker/`. It takes one line from a made-up corner shop's bank statement or paper register, looks up the shop's categories with a tool, and suggests one. If it is unsure, it leaves the line to a person.

- **First real run:** a clear bank line on Sonnet 5.6, with 2 model calls, cost $0.0038 and stopped because the model answered. The record is in `trace.json`.
- **Second real run:** the unclear register line "Customer 12, 850" cost $0.0042, and the worker answered `NEEDS A PERSON`. The record is in `trace-unclear-line.json`.
- **Tests:** 5 tests run from the saved answers with no key. I saw the turn-cap test fail when the cap was removed, and pass when it was put back.
- **To run the tests:** `nvm use`, `npm install`, then `npm test` in that folder.

## Dr. Gilsdorf rounds

Graded by Claude Code.

- **Round 1:** correctness 8.5/10, safety and privacy 9.5/10, clarity 8.5/10. Two safety behaviours had no test, a code comment understated how far the last call can go over the dollar cap, and two notes were too general.
- **Round 2:** correctness 9/10, safety and privacy 9.5/10, clarity 9/10.
  - **Correctness:** 5 of 5 tests and the type check pass. The tests for the turn cap, the dollar cap, a wrong tool input and a cut-off reply each failed when that part of the code was broken.
  - **Safety and privacy:** the checker found no key and no personal details. `.env` is ignored by Git, and all shop data is made up.
  - **Clarity:** the code is short and commented, and the corrected comment gives the real numbers.

- **Round 3:** correctness 9.5/10, safety and privacy 9.5/10, clarity 9/10. A second real run showed the worker leaving an unclear line to a person.

**Still open:** two runs don't show how often the worker is right, which step 6 teaches how to measure. An accountant hasn't checked the categories, which must happen before a real shop relies on them.

## Key and spending limit

The key's Console workspace has a monthly spending limit of $50. The key is only in the git-ignored `.env`.

## The six words

- **Model:** the AI that reads my text predicts the next token and reply me back in tokens, such as Sonnet 5.6. It remembers nothing between calls, so we send the chat history again each time.
- **Token:** Model doesn't know the word. It splits that in to chunks. The one chunk is called a token. We pay in tokens, models context window is also measured in tokens. 
- **Tool:** a function the model can ask for. Our code runs it and sends the result back to the model.
- **Agent loop:** our code calls the model, runs the tool it asks for, adds the result to the chat history and calls it again, until it answers or reaches the cap of 5 turns or 5 cents.
- **MCP server:** a standard way to offer our tools, so they can work inside Claude and ChatGPT without a new app. We haven't built it yet.
- **AI Worker:** an agent loop that a business can depend on. Ours is not one yet: it still needs memory, a reviewer and testing on realistic shop data.

## Practice

Practice: 9 of 11 (1 D, 2 C, 3 A, 4 C, 5 C D, 6 B, 7 B, 8 C, 9 D, 10 A, 11 B)
Missed: 4 (Domain 4, 4.2, re-read Key concepts), 7 (Domain 4, 4.2, re-read Key concepts)

## What I would do differently

There wasn't much complexity in this step, so there is nothing I would do differently.

## Reflection

- What I learned: I learned how to call the model and how to implement an agentic loop. We built a small piece of code that calls the model, adds the previous chat history to each new call, and uses a tool we built. We capped it at 5 turns and at $0.05.
- What was hard, and how I got past it: Nothing was actually hard. Everything was simple, because I already have experience of this.
- What I will learn next on my own: I will learn how to add memory to a worker.
