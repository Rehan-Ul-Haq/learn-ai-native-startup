import type Anthropic from "@anthropic-ai/sdk";

// Everything here is made up: a pretend corner shop and its list of categories.
// The list is a draft. An accountant must check it before a real shop relies on it.
const CATEGORIES = {
  bank: [
    "Stock purchases: goods bought to sell again",
    "Rent",
    "Electricity and utilities",
    "Staff wages",
    "Bank charges",
    "Card and transfer sales received",
  ],
  register: [
    "Cash sales: paid for on the day",
    "Credit sales: goods given now, customer still owes the money",
    "Credit repaid: a customer paying back money owed",
    "Small shop expenses paid from the till",
  ],
};

// What the model is told about the tool. It decides when to use it from this text.
export const lookupCategoriesTool: Anthropic.Tool = {
  name: "lookupCategories",
  description:
    "Returns the shop's own list of categories for one source of records. " +
    "Call it before suggesting a category, because each shop has its own list. " +
    "Use 'bank' for a bank statement line and 'register' for a line from the paper register.",
  input_schema: {
    type: "object",
    properties: { source: { type: "string", enum: ["bank", "register"] } },
    required: ["source"],
    additionalProperties: false,
  },
  strict: true, // ask the API to make the input match the schema
};

// What runs when the model asks. The model never says which shop it is:
// in the real product that comes from the signed-in user.
export function lookupCategories(input: unknown): string {
  const source = (input as { source?: unknown } | null)?.source;
  if (source !== "bank" && source !== "register") {
    throw new Error("source must be 'bank' or 'register'");
  }
  return JSON.stringify(CATEGORIES[source]);
}
