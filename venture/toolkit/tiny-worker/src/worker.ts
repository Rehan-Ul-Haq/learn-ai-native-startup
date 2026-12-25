import type Anthropic from "@anthropic-ai/sdk";
import { lookupCategories, lookupCategoriesTool } from "./tool.ts";

// US dollars per million tokens, checked 2026-12-25. Update these if prices change,
// because the dollar cap is only as right as this table.
export const PRICES = {
  "claude-opus-5-6": { input: 4, output: 20 },
  "claude-sonnet-5-6": { input: 2, output: 10 },
  "claude-haiku-5-5": { input: 0.1, output: 0.5 },
} as const;
export type ModelId = keyof typeof PRICES;
export const DEFAULT_MODEL: ModelId = "claude-sonnet-5-6";

export const MAX_TURNS = 5;
export const MAX_COST_USD = 0.05;
// Limits one answer. The dollar cap is checked after each call, so the last call can go over it:
// by up to about 2 cents on Sonnet 5.6 or 4 cents on Opus 5.6, plus that call's input tokens.
const MAX_OUTPUT_TOKENS = 2000;

const SYSTEM = `You suggest a bookkeeping category for one line from a small shop's records.
Look up the shop's categories first, and only suggest a category from that list.
If no category clearly fits, or the line could mean two things, don't guess: leave it to a person.
Reply in exactly two lines:
Category: <a category from the list, or NEEDS A PERSON>
Why: <one short sentence>`;

export type CallTrace = {
  turn: number;
  inputTokens: number;
  outputTokens: number;
  costUsd: number;
  ms: number;
  toolsRequested: { name: string; input: unknown }[];
  modelStopReason: string | null;
};

export type RunResult = {
  task: string;
  model: ModelId;
  stoppedBecause: "answered" | "turn_cap" | "dollar_cap" | "model_stopped_early";
  answer: string | null;
  totalCostUsd: number;
  calls: CallTrace[];
};

// The model call is passed in, so a test can hand over recorded answers instead.
export type CallModel = (
  request: Anthropic.MessageCreateParamsNonStreaming,
) => Promise<Anthropic.Message>;

export async function runWorker(
  task: string,
  callModel: CallModel,
  model: ModelId = DEFAULT_MODEL,
): Promise<RunResult> {
  // The model remembers nothing between calls, so we resend this whole list each turn.
  const messages: Anthropic.MessageParam[] = [{ role: "user", content: task }];
  const calls: CallTrace[] = [];
  let totalCostUsd = 0;

  const finish = (
    stoppedBecause: RunResult["stoppedBecause"],
    answer: string | null = null,
  ): RunResult => ({ task, model, stoppedBecause, answer, totalCostUsd, calls });

  // Turn cap: this loop cannot go round more than MAX_TURNS times.
  for (let turn = 1; turn <= MAX_TURNS; turn++) {
    const startedAt = Date.now();
    const response = await callModel({
      model,
      max_tokens: MAX_OUTPUT_TOKENS,
      system: SYSTEM,
      tools: [lookupCategoriesTool],
      messages: [...messages],
    });

    // Trace: write down what this call used, cost and asked for.
    const { input_tokens, output_tokens } = response.usage;
    const price = PRICES[model];
    const costUsd = (input_tokens * price.input + output_tokens * price.output) / 1_000_000;
    totalCostUsd += costUsd;
    const toolCalls = response.content.filter((block) => block.type === "tool_use");
    calls.push({
      turn,
      inputTokens: input_tokens,
      outputTokens: output_tokens,
      costUsd,
      ms: Date.now() - startedAt,
      toolsRequested: toolCalls.map(({ name, input }) => ({ name, input })),
      modelStopReason: response.stop_reason,
    });

    // The model finished: return its answer.
    if (response.stop_reason === "end_turn") {
      const answer = response.content
        .filter((block) => block.type === "text")
        .map((block) => block.text)
        .join("\n");
      return finish("answered", answer);
    }
    // Anything else that isn't a tool request (cut off, refused) is not an answer.
    if (response.stop_reason !== "tool_use") return finish("model_stopped_early");

    // Dollar cap: checked before we pay for another call.
    if (totalCostUsd >= MAX_COST_USD) return finish("dollar_cap");

    // The model asked for a tool: run it, then send its request and our result back.
    const results: Anthropic.ToolResultBlockParam[] = toolCalls.map((call) => {
      try {
        if (call.name !== lookupCategoriesTool.name) throw new Error(`no tool named ${call.name}`);
        return { type: "tool_result", tool_use_id: call.id, content: lookupCategories(call.input) };
      } catch (error) {
        // Tell the model what went wrong, so it can correct itself.
        return { type: "tool_result", tool_use_id: call.id, content: String(error), is_error: true };
      }
    });
    messages.push({ role: "assistant", content: response.content });
    messages.push({ role: "user", content: results });
  }

  return finish("turn_cap");
}
