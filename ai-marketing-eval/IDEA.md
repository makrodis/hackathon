# IDEA — AI marketing track (sponsor: Profound)

## Chosen idea: PlanFit — "Which brands actually qualify?" pricing-plan knowledge eval

Buyers ask assistants "best X for Y under $Z" and Profound found answers for one product ranging from $100 to $2,400/seat: models confuse plans, seat counts and billing periods, and quote stale prices. PlanFit is a set of 30-40 dated "best X for Y" buyer prompts over 4-6 SaaS/consumer-subscription categories (cloud backup, password managers, VPNs, LLM API, email marketing, video conferencing). For each prompt we fix a closed candidate list of 5-6 brands (lettered A-F, following Malthouse et al.'s "list competitors first" design) and the buyer's constraints (budget, seats/family size, billing period, must-have feature). The answer is the exact set of qualifying letters (e.g. `B,D`), or for a sub-type, a single number (effective monthly cost in USD for the cheapest qualifying plan). Ground truth is built in advance from each vendor's official pricing/plan-limits page, saved with a snapshot date and URL (this also gives the "acceptable source URLs" field the track requires). Conditions: A) closed-book; B) + ~150-250-word excerpt of the relevant official pricing pages (plan names, prices, billing period, seat/device limits) — the model must still apply constraints to pick the set; C) + an unrelated pricing-like passage of same length (a different category's pricing). The A-vs-B gap measures missing *current plan/pricing knowledge*, not reasoning; C rules out "more context helps". Output JSONL rows: `{id, category, prompt, candidates, acceptable_answers:[...], source_urls:[...], snapshot_date, knowledge_type, reference_passage, distractor_passage}`; pass/fail exact-set match (plus partial Jaccard reported separately), pure code grading, no LLM judge.

## Knowledge categories (to report which gives biggest gap)
1. **Current list price** (incl. 2025-2026 price changes after training cutoffs).
2. **Plan/tier structure** — what a family/team plan includes (seat/user/device caps).
3. **Billing-period semantics** — "$X/mo billed annually" vs monthly price; annual-only plans.
4. **Feature gating** — which tier includes a must-have feature (e.g. SSO, unlimited storage, API access).
5. (optional) **Usage-based pricing** — per-token / per-contact metering (e.g. LLM API, email marketing contact tiers).

## 3 example task sketches
1. *Cloud backup, family plan.* "A family of 5 wants unlimited-device cloud backup, paid monthly (not annually), under $10/month total. Candidates: A) Backblaze Personal B) iDrive Personal C) Carbonite D) pCloud Family E) Google One. Answer with the letters of ALL qualifying options, comma-separated, or NONE." Source: official pricing pages, e.g. https://www.backblaze.com/cloud-backup/pricing, https://www.idrive.com/pricing, https://one.google.com/about/plans (snapshot date recorded). Knowledge type: tier structure + billing period.
2. *Password manager, team with SSO.* "A 12-person startup needs a password manager with SAML SSO, budget $5/user/month billed annually. Candidates: A) 1Password Teams Starter B) 1Password Business C) Bitwarden Teams D) Bitwarden Enterprise E) Dashlane Business. Which qualify?" Sources: https://1password.com/pricing, https://bitwarden.com/pricing/business/, https://www.dashlane.com/pricing. Knowledge type: feature gating + per-seat price + team-size caps (1Password Teams Starter is capped at 10 users).
3. *LLM API cost (numeric).* "Cheapest of these models' cost in USD to process 10M input + 2M output tokens at standard (non-batch) rates: A) GPT-4.1-mini B) Claude Haiku 4.5 C) Gemini 2.5 Flash. Answer the letter and the cost to 2 decimals." Sources: https://openai.com/api/pricing, https://www.anthropic.com/pricing, https://ai.google.dev/gemini-api/docs/pricing. Knowledge type: current price (post-cutoff) + usage-based pricing.

## Scoring table (1-5; Imp=importance, Nov=novelty, Thesis=thesis fit, Grad=objective gradability, Feas=2h feasibility, Track=sponsor fit)
| # | Candidate | Imp | Nov | Thesis | Grad | Feas | Track | Total | Status |
|---|---|---|---|---|---|---|---|---|---|
| 1 | **PlanFit: qualifying-brand set under plan/seat/billing constraints (closed candidate list, official pricing pages)** | 5 | 4 | 5 | 5 | 4 | 5 | **28** | **WINNER** |
| 2 | Price-claim plan/billing disambiguation: given a quoted price "$X", identify which plan + billing period of brand Y it is (MCQ) | 4 | 4 | 5 | 5 | 5 | 4 | **27** | **RUNNER-UP** |
| 3 | Citation-URL faithfulness: model gives price + source URL; we check URL opens and supports plan/period | 5 | 3 | 3 | 3 | 2 | 5 | 21 | Rejected: needs live fetching/agentic infra, link checks not knowledge; "Cited but Not Verified" already does it |
| 4 | Ad-platform policy compliance (Google Ads / Meta restricted categories, 2025-26 policy changes): is this ad allowed? letter | 4 | 4 | 5 | 4 | 4 | 2 | 23 | Rejected for this track: off Profound's brand-recommendation/citation focus |
| 5 | FTC endorsement/"Made in USA"/review-rule (2024 Fake Reviews Rule) compliance MCQ | 4 | 4 | 5 | 4 | 4 | 2 | 23 | Rejected: legal-marketing, not sponsor's ask |
| 6 | Platform ad spec limits (char limits for RSA headlines, Meta primary text, X, LinkedIn) exact numbers | 3 | 3 | 5 | 5 | 5 | 2 | 23 | Rejected: low sponsor fit, trivia-like |
| 7 | GEO/AI-search visibility rules (robots.txt AI crawler user-agent tokens: GPTBot, OAI-SearchBot, ClaudeBot, Google-Extended, PerplexityBot) exact token | 4 | 4 | 5 | 5 | 5 | 3 | 26 | Rejected (close 3rd): good but small item pool (~15 distinct facts), <20/category |
| 8 | Open-ended "best X for Y" brand ranking vs. expert list (CARTBench-style) | 5 | 2 | 2 | 3 | 3 | 5 | 20 | Rejected: existing evals (CARTBench, Malthouse); ground truth subjective |
| 9 | Product spec QA from catalog (laptop RAM/battery specs) | 3 | 2 | 4 | 5 | 4 | 3 | 21 | Rejected: well covered by product-QA benchmarks; weak marketing angle |
| 10 | Email deliverability rules (Gmail/Yahoo 2024 bulk-sender: spam-rate threshold, one-click unsubscribe RFC 8058, DMARC) MCQ | 4 | 4 | 5 | 5 | 4 | 2 | 24 | Rejected for track fit (good for a martech track) |
| 11 | Pure price-arithmetic word problems with prices given | 2 | 1 | 1 | 5 | 5 | 2 | 16 | Rejected: mainly math/reasoning, no knowledge gap |

## Rationale
Profound's two asks are brand-recommendation accuracy against a pre-decided ground-truth list and correct plan/billing-period interpretation; PlanFit tests exactly that with a closed candidate list and exact-set grading, so it is code-gradable and reproducible with no LLM judge. The failure is clearly knowledge, not reasoning: the constraint check is trivial once the plan table is in context (condition B), so the A-vs-B gap isolates missing/stale pricing and tier knowledge, and the C control rules out context-length effects. Prices and tiers change often (many 2025-26 changes), so strong models should land in the 20-80% closed-book band, and the per-knowledge-type breakdown tells model builders which data (fresh pricing pages, plan-limit tables, billing semantics) to add.

Caveats to state in README: ground truth is dated (snapshot date per item); regional pricing/taxes excluded (US, USD, pre-tax); promos excluded; 20+ items per category may be reached only for 2-3 categories within 2h — smaller categories named in README.

## Runner-up: PriceClaim — plan & billing-period disambiguation
Given a brand and a quoted price (e.g. "Dropbox, $11.99/month"), pick which plan + billing period (+ seat basis) it corresponds to from 4-5 lettered options, or "no current plan at this price". Same A/B/C design, same official pricing sources; even faster to write, directly targets Profound's "a $10 individual-plan page is not evidence for a $10 family plan" example.
