// Runs the worker once for real. This costs money.
//   npm start -- "the line to categorise" [model]
import { writeFileSync } from "node:fs";
import Anthropic from "@anthropic-ai/sdk";
import { DEFAULT_MODEL, PRICES, runWorker, type ModelId } from "./worker.ts";

const [task, model = DEFAULT_MODEL] = process.argv.slice(2);
if (!task || !Object.hasOwn(PRICES, model)) {
  console.error(`Usage: npm start -- "<task>" [${Object.keys(PRICES).join(" | ")}]`);
  process.exit(1);
}

const client = new Anthropic(); // reads ANTHROPIC_API_KEY, which npm start loads from .env
const recorded: Anthropic.Message[] = [];

const result = await runWorker(
  task,
  async (request) => {
    const response = await client.messages.create(request);
    recorded.push(response); // keep the model's answers, so tests can replay them for free
    return response;
  },
  model as ModelId,
);

writeFileSync("trace.json", JSON.stringify(result, null, 2) + "\n");
// Copy this into test/fixtures/ to use the run in a test.
writeFileSync("last-recording.json", JSON.stringify(recorded, null, 2) + "\n");
console.log(JSON.stringify(result, null, 2));
