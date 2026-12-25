// Replays saved model answers, so these tests need no key, no network and no money.
import { readFileSync } from "node:fs";
import type Anthropic from "@anthropic-ai/sdk";
import { beforeEach, expect, test, vi } from "vitest";
import { MAX_COST_USD, MAX_TURNS, runWorker, type CallModel } from "../src/worker.ts";

const TASK = "Suggest a category for the bank line 'METRO FLOUR SUPPLY 4,250.00 DR' and say why";
const realRun: Anthropic.Message[] = JSON.parse(
  readFileSync(new URL("./fixtures/real-run.json", import.meta.url), "utf8"),
);
const asksForTool = realRun[0]!;

// Any attempt to reach the network fails the test.
beforeEach(() => {
  vi.stubGlobal("fetch", () => {
    throw new Error("a test tried to use the network");
  });
});

test("the real run calls the tool once with the right input, then stops on the answer", async () => {
  const requests: Anthropic.MessageCreateParamsNonStreaming[] = [];
  const replay: CallModel = async (request) => {
    requests.push(request);
    return realRun[requests.length - 1]!;
  };

  const result = await runWorker(TASK, replay);

  expect(result.calls.flatMap((call) => call.toolsRequested)).toEqual([
    { name: "lookupCategories", input: { source: "bank" } },
  ]);
  expect(result.stoppedBecause).toBe("answered");
  expect(result.answer).toContain("Category: Stock purchases");
  // The tool really ran: its result went back to the model in the second call.
  expect(JSON.stringify(requests[1]!.messages.at(-1))).toContain("Stock purchases");
});

test("a model that keeps asking for the tool is stopped by the turn cap", async () => {
  const result = await runWorker(TASK, async () => asksForTool);

  expect(result.stoppedBecause).toBe("turn_cap");
  expect(result.calls).toHaveLength(MAX_TURNS);
  expect(MAX_TURNS).toBe(5);
  expect(result.answer).toBeNull();
});

test("expensive calls are stopped by the dollar cap before the turn cap", async () => {
  // The recorded answer, with its token count raised so each call costs 3 cents.
  const expensive = { ...asksForTool, usage: { ...asksForTool.usage, input_tokens: 15_000, output_tokens: 0 } };

  const result = await runWorker(TASK, async () => expensive);

  expect(result.stoppedBecause).toBe("dollar_cap");
  expect(result.calls).toHaveLength(2);
  expect(result.totalCostUsd).toBeGreaterThanOrEqual(MAX_COST_USD);
});

test("a wrong tool input goes back to the model as an error, and the run continues", async () => {
  // The recorded request, changed to ask for a source that doesn't exist.
  const wrongInput = {
    ...asksForTool,
    content: asksForTool.content.map((block) =>
      block.type === "tool_use" ? { ...block, input: { source: "petty cash" } } : block,
    ),
  };
  const requests: Anthropic.MessageCreateParamsNonStreaming[] = [];
  const replay: CallModel = async (request) => {
    requests.push(request);
    return requests.length === 1 ? wrongInput : realRun[1]!;
  };

  const result = await runWorker(TASK, replay);

  expect(requests[1]!.messages.at(-1)!.content).toMatchObject([{ type: "tool_result", is_error: true }]);
  expect(result.stoppedBecause).toBe("answered");
});

test("a reply that was cut off is not treated as an answer", async () => {
  const cutOff = { ...realRun[1]!, stop_reason: "max_tokens" as const };

  const result = await runWorker(TASK, async () => cutOff);

  expect(result.stoppedBecause).toBe("model_stopped_early");
  expect(result.answer).toBeNull();
});
