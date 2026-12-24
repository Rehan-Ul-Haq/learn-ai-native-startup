# Founding Across Borders

An AI-native company can sell to customers anywhere from its first month. Your customers may be in another country, your payment processor in a third, and your model provider in a fourth. This guide is written for founders in any country. It doesn't assume where you live or where your customers are. It names the questions every founder who sells across borders must answer, and the step in this academy where you answer each one.

> [!IMPORTANT]
> **This is not legal or tax advice.** Company, tax, payment and data-protection rules differ by country and change often. Use this guide to know what to ask. Then check each answer against the official source for the countries involved, and have a qualified local accountant or lawyer review it before you sign, charge or file. Write what you decided, and who confirmed it, in the step's `NOTES.md`.

## The seven questions

### 1. Where is your company registered, and when?

You can start the Idea stage without a company. You usually need one before you sign a pilot agreement or take payment (steps 26 and 37).

- **The usual choices:** a company where you live; a company in the market where most of your customers buy; or, later, a structure with both.
- **What decides it:** where your customers expect their supplier to be, which payment processors serve that country, the cost of keeping the company in good standing every year, the tax agreements between the countries involved, and what future investors expect.
- **A sensible default:** register where you live, unless your customers, your processor or an investor gives you a concrete reason not to. Moving later is possible, but it costs money and paperwork.

### 2. How do customers in other countries pay you?

- **Check availability first.** Payment processors serve some countries and not others, both for registering a business and for paying out. Check [Stripe's global availability](https://stripe.com/global), and the official pages of the other processors available where your company is registered. Step 37 has you record this in `payments-from-abroad.md`.
- **Your own account, or a merchant of record.** With your own processor account, you collect the money and you handle sales tax, VAT or GST yourself. A *merchant of record* service sells to your customer on your behalf, so it collects and pays those taxes in many countries, and in return it charges a higher fee. Choose with numbers from step 36.
- **Currency.** Price in the currency your buyers budget in (step 13). Know your processor's conversion fees, payout times and payout currency, and put them in your contribution statement.

### 3. What do your contracts say?

From the first pilot, a plain written agreement protects both sides (steps 26, 37 and 47). For a customer in another country, also settle:

- **Governing law and disputes:** which country's law applies, and how a dispute is resolved.
- **Money:** the currency, the payment terms, who pays bank and transfer fees, and what happens if a payment is late.
- **Data:** a data processing agreement that says what you process for them, where it is stored, and which subprocessors (including your model provider) see it.
- **Ownership and liability:** who owns the outputs and your method, and a cap on your liability.

Use plain words, keep the signed originals outside Git ([privacy and evidence](privacy-and-evidence.md)), and have a lawyer review the templates once before you rely on them.

### 4. What tax do you owe, and where?

Ask your accountant about each of these for every country you sell into:

- **Income or corporate tax** where your company is registered, and where you live.
- **Sales tax, VAT or GST on digital services**, which many countries charge where the *buyer* is, sometimes from the first sale.
- **Withholding tax** that a foreign customer may deduct from your invoice, and whether a tax treaty reduces it.
- **Records:** keep every invoice, payout and fee, reconciled monthly (step 36). Your model provider and cloud bills are business costs too.

Plan for tax in your price and your financial model (steps 13 and 49). Never ignore an obligation because it is hard to look up.

### 5. Whose data-protection rules apply?

Your customers' law usually follows their data, wherever your servers are. Step 33 has you map the frameworks your target buyers will ask about. Across borders, also check:

- **Where data is stored and processed**, and whether a customer requires it to stay in a region.
- **Your subprocessors:** your model provider, database and cloud host, and where each one processes data.
- **Rules on AI:** some countries regulate automated decisions or AI systems directly. Say in your contract and your product which decisions a person signs.

### 6. Can you serve this customer at all?

- **Supported regions.** Model providers, cloud hosts and payment processors each list the countries they serve, for example [Anthropic's supported countries](https://www.anthropic.com/supported-countries). Check that you and your customers are covered before you promise a launch.
- **Sanctions and export rules.** Check that a customer, and the country they operate in, isn't subject to sanctions that your bank, your processor or your providers must follow.

### 7. Why would a buyer abroad trust you?

A buyer who has never met you needs evidence that you are real and reliable:

- A registered company, a website on your own domain, and email from that domain.
- Proof of results: an approved case study and a reference by role (step 50).
- A security and compliance pack ready before they ask (steps 33 and 47).
- A small, paid pilot with a contract of success, instead of a large first commitment (step 26).
- Service hours that overlap theirs, with response times written down (step 47).

## Where the academy answers each question

| Question | Steps |
| --- | --- |
| 1. Where your company is registered | 26 (before a signed pilot), 49 |
| 2. How customers abroad pay you | 13, 36, 37 |
| 3. Contracts across borders | 26, 37, 47 |
| 4. Tax | 13, 36, 49 |
| 5. Data protection | 24, 30, 33 |
| 6. Supported regions and sanctions | 2, 16, 37 |
| 7. Trust from abroad | 26, 33, 47, 48, 50 |

---

[Back to the academy README](../README.md)
