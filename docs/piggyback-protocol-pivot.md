# The PPP Strategy: The Piggyback Protocol Pivot

How a new AI-native company gets into a mature market that incumbents already own. The **Piggyback Protocol Pivot (PPP)** is this academy's market-entry strategy, and its answer to the third of the [three questions every AI-native founder must answer](../README.md#three-questions-one-academy): after what to build (a Universal AI Application) and how to build it (durable AI Workers, MCP Apps and the three governed systems of record), **how does a new AI-native startup enter an established market dominated by incumbents?** It answers a question the [Universal AI Application guide](universal-ai-application.md) leaves open: **in what order** you reach your customers and own the relationship.

## The problem it solves

An AI-native startup entering a mature, fragmented market (accounting, learning management, CRM, e-commerce, HR) meets four obstacles at once:

- **High customer acquisition cost.** Buyers are loyal to the systems they already run.
- **Domain knowledge.** You don't yet know the industry's workflows and edge cases.
- **Integration mess.** Every incumbent has its own API, data formats and quirks.
- **Low trust.** Nobody hands a new company their books, their students or their customers.

Asking a customer to move their records to your new platform on day one runs into all four. PPP turns them around: start inside the systems customers already trust, learn there, and become independent once the evidence says you can.

## The three moves

| Move | What it means | In this academy |
| --- | --- | --- |
| **1. Piggyback** | Reach customers through the platforms they already use instead of asking them to come to you. Two kinds count: the **AI apps' directories** (Claude, ChatGPT) and the **incumbents' own marketplaces** (for example the QuickBooks, Xero or Shopify app stores, or Salesforce AppExchange) | Your MCP connector and apps (steps 21 to 23, 38 to 40); a marketplace listing as a channel (step 41); your first external adapter, with the vendor's app review (step 45) |
| **2. Protocol** | Put one standard contract over many incumbent systems, so your worker does the same job whichever system a customer runs | The DSoR **port** with one **adapter** per vendor and one contract test suite (steps 17, 18 and 45); MCP as the one way AI apps reach your tools (step 21) |
| **3. Pivot** | When the evidence is in, move from depending on others' platforms to your own: direct sign-up and billing, and, where customers want it, your own native records | Your direct channel (steps 20, 37); the native Neon adapter (step 18); the pivot decision with its triggers (step 45) |

On top of the three moves sits the **expert-in-the-middle**: an AI Worker between the customer and their systems that works like an experienced professional, monitoring, reconciling, filing and escalating, and that collects the domain knowledge the pivot needs. In this academy that is your AI Worker, reading your expert's approved rules from the KSoR and acting only through the DSoR door.

## Two routes, chosen in step 7

PPP is a choice of route, not a rule. Record your route in `venture/docs/vertical-decision.md` (step 7) and revisit it at each gate.

- **Piggyback first.** Your buyers' work already lives in a few incumbent systems that have stable APIs and busy marketplaces. Plan to work inside those systems: your worker does the work in the customer's own system, and you list where they shop for add-ons. Expect each vendor's app review to take weeks, so start it early.
- **Native first.** No incumbent dominates, the work lives in spreadsheets, email or paper, or the incumbents' APIs can't do the job. Build your own records first (the native Neon adapter) and add adapters as customers ask.

**Ledger Desk** builds native first in the MVP, because a sandbox and a vendor review shouldn't block the first pilot, and pilots start from an import of what the shop's current system exports (step 26). It then piggybacks on QuickBooks Online and Xero in step 45, so customers keep their books where they are. A founder whose buyers all run one system can choose piggyback first and build that vendor's adapter as the first adapter in step 18, keeping every door test.

## Choosing a market for PPP

Four questions, asked in step 7 alongside the eight tests:

1. **API maturity.** Do the major vendors offer complete, stable APIs that let you do the work, including writes?
2. **Marketplace presence.** Do they run app stores where your buyers actually look for add-ons?
3. **Fragmentation.** Are there several competing systems and no standard between them, so one contract over all of them is worth something?
4. **AI applicability.** Is there recurring, checkable work an AI Worker can do inside those systems?

Four yeses make piggyback first attractive. Mostly noes point to native first.

## When to pivot, and whether to

**The pivot is optional.** Its goal is independence and bargaining power, not replacing the incumbents. Many ventures will do best staying the expert-in-the-middle for good: doing the work inside the systems customers already run, while owning the core, the knowledge, the records of the work and a direct relationship with each customer. Building your own native platform (a full accounting ledger, say) brings maintenance, regulation and support you may never need. Pivot only when your own numbers say it pays.

Pivot on data, not emotion. Write your triggers down in step 45 (`venture/docs/moat.md`) and check them at each review:

- **Market validation.** Product-market fit signals hold across more than one vendor's customers.
- **Domain expertise.** Your edge-case suite and KSoR cover what the incumbents' customers actually hit.
- **Scale.** Enough customers that direct acquisition through your own channel pays back (step 41's CAC by channel).
- **Pressure.** An incumbent copies your feature, changes its API terms or restricts its marketplace.

Turn each trigger into a measure with a threshold you set for your venture (there are no universal targets), and record where it stands today:

| Decision factor | Example measure |
| --- | --- |
| Customer acquisition | Direct-channel CAC compared with marketplace CAC (step 41) |
| Platform dependency | Share of revenue that depends on one incumbent |
| Domain expertise | Pass rate on held-out edge cases from real work (step 45) |
| Integration cost | Monthly cost to maintain each vendor adapter |
| Native demand | Customers who have asked, in writing, for your own records |
| Financial viability | Contribution per customer after migration and infrastructure costs (step 36) |

The pivot keeps the customer's choice. Some customers will want your native records; many will want to stay in the system they know. Because your tools call the port, not a vendor, both stay supported.

## What the worker may learn, and what it may not

The expert-in-the-middle grows more valuable as it learns, and that learning is part of your moat. But working inside a customer's system does not make what it sees there yours to reuse.

- **A customer's records stay that customer's.** Their transactions, names, amounts and documents are confidential to their company. They live under that company's walls (step 30) and are deleted with it.
- **Only general professional knowledge is shared.** A pattern seen across many customers (an edge case, a better procedure) can become shared knowledge only as a **draft** in your KSoR, written without any customer's details, and approved by your expert (step 43). Lessons stay inside the company they came from unless they are approved as shared.
- **Your contract says so.** Tell customers what the worker learns from their work and what never leaves their company, in your terms and in your [privacy rules](privacy-and-evidence.md), and keep to it.

## Risks to manage

| Risk | What to do |
| --- | --- |
| A vendor's API terms forbid or restrict what you do | Read the terms and the marketplace rules before you build (step 45), and keep a direct channel from the start |
| A vendor changes or breaks its API | Contract tests against each sandbox, run nightly; a stale-data rule; the adapter declares what it can't do |
| Rate limits cap your growth | Respect them in the adapter, cache only what the mirror rule allows, and talk to the vendor about higher tiers |
| The platform shuts you out, changes its terms or raises its prices | Run the platform cut-off test in step 45 from your own data, rehearse it in staging, and keep your own billing relationship and a direct channel from the start |
| The incumbent builds the same AI feature | Your moat is the expert's knowledge, the edge cases and the evidence of results (step 45), not the integration |
| Privacy rules differ across countries | [Founding across borders](founding-across-borders.md) and the security and compliance work in steps 24 and 33 |

## Honest limits

- **MCP doesn't unify vendors' data for you.** MCP standardizes how AI apps call your tools. Turning QuickBooks, Xero and Odoo into one contract is your own work, in the DSoR port and its adapters.
- **Measure your own numbers.** Marketplaces can lower what a customer costs to win, and working inside real systems can speed up what you learn, but how much is different for every venture. Treat any figure as a hypothesis: step 41's experiments and CAC by channel tell you what is true for yours.
- **Piggybacking is a dependency.** Until you pivot, a vendor's review, terms or pricing can change your business. That is why the academy keeps your core, your records of the work and a direct channel yours from the first day.

---

[Back to the README](../README.md)
