# Chosen idea: OutboundComply — the rules a sales agent must know before it hits "send"

**One paragraph.** Rox's own track page asks: a buyer says on June 9 "stop emailing me" — does the
June 11 follow-up still go out? Revenue Bench tests whether agents *follow instructions in a deal
folder*; it never tests whether the agent *knows the external rules* that govern outbound sales.
OutboundComply is 20-40 short text tasks drawn from real SDR/AE/RevOps decisions (may I email this
contact? by what date must this opt-out be honored? which consent window applies? does this sequence
meet Gmail/Outlook bulk-sender rules? may I call/text this number?). Each task has a strictly
formatted answer (letter, Y/N, ISO date, integer) graded by exact match, and each answer is grounded
in a public regulator/provider page (FTC CAN-SPAM, CRTC/CASL, ICO/PECR, FCC TCPA orders, Google and
Microsoft sender requirements, RFC 8058). The rules are jurisdiction-specific, numeric (10 business
days, 2 years vs 6 months, 2 days, 5,000/day, 0.3%) and several changed in 2024-2025, so models that
reason fine fail on missing or stale facts — exactly the hackathon thesis. Condition B gives the rule
text (~150-250 words) without the answer; condition C gives an equally long unrelated sales-ops passage.

## Knowledge categories (report gap per category)
1. **Email law, North America** — CAN-SPAM (US), CASL (Canada: implied-consent windows, unsubscribe deadline, ID requirements).
2. **Email law, UK/EU** — UK PECR corporate vs individual subscribers, Data (Use and Access) Act 2025 changes, GDPR legitimate-interest / German UWG §7 B2B consent.
3. **Phone/SMS outreach** — FCC TCPA (consent-revocation rule 2025, quiet hours 8am-9pm, DNC), state mini-TCPAs.
4. **Inbox-provider technical rules (2024-2025)** — Google/Yahoo bulk-sender requirements (Feb 2024), Microsoft Outlook.com requirements (May 2025), RFC 8058 one-click unsubscribe, SPF/DKIM/DMARC alignment.
5. **Date/deadline application** — business-day counting for opt-outs, consent-expiry dates (tests applying, not just recalling).

## Example task sketches
1. *CASL implied consent.* "A contact at a Toronto company bought a subscription from you; the purchase
   closed 2024-03-15, no express consent was ever given. What is the last date (YYYY-MM-DD) on which you may
   send them a commercial electronic message relying on implied consent?" Answer: 2026-03-15 (2-year
   existing-business-relationship window from purchase; inquiries only get 6 months). Source: CASL S.C. 2010 c.23
   s.10(10); CRTC "Frequently asked questions about Canada's Anti-Spam Legislation".
2. *Gmail one-click unsubscribe.* "You send ~8,000 emails/day to Gmail addresses. A recipient uses the
   one-click unsubscribe on Mon 2025-06-09. Per Google's sender guidelines, by what date must you stop
   sending to them? Also, what is the maximum user-reported spam rate Google says you must never reach
   (percent)?" Answer: 2025-06-11; 0.3. Source: Google Workspace Admin Help "Email sender guidelines" +
   RFC 8058. (Contrast: CAN-SPAM allows 10 business days — tests that the stricter provider rule is known.)
3. *UK PECR B2B email.* "You want to cold-email (no prior consent, no soft opt-in) (A) a named employee
   at a UK limited company, (B) a UK sole trader, (C) an ordinary partnership in England. Which may you
   email without consent under PECR? Answer as a sorted list of letters." Answer: A. Source: ICO guide
   to PECR, "Electronic mail marketing" (corporate vs individual subscribers; sole traders and some
   partnerships count as individuals).

## Scoring table (1-5; Imp=importance, Nov=novelty, Thes=thesis fit, Grad=objective gradability, Feas=2h text/public sources, Track=Rox/RevBench fit)

| # | Candidate | Imp | Nov | Thes | Grad | Feas | Track | Total | Status |
|---|---|---|---|---|---|---|---|---|---|
| 1 | **OutboundComply: outbound email/phone compliance + inbox-provider rules** | 5 | 5 | 5 | 5 | 5 | 5 | **30** | **Chosen** — directly matches Rox's "stop emailing me" idea; numeric, jurisdictional, 2024-25 changes |
| 2 | SaaS quote tax: US state SaaS taxability + economic-nexus thresholds, EU VAT reverse charge | 5 | 5 | 5 | 5 | 4 | 4 | 28 | **Runner-up** — fits the quote task; state rules change (e.g. 200-transaction thresholds dropped 2024-26); slightly more source wrangling |
| 3 | Public-sector selling: FAR thresholds (micro-purchase/SAT after Oct 2025 adjustment), GSA MAS, set-asides | 4 | 5 | 5 | 5 | 4 | 3 | 26 | Survivor — strong knowledge, weaker tie to Rox's commercial sales agents |
| 4 | Deal-desk ASC 606 / IFRS 15: bookings vs revenue, contract modifications, SSP allocation | 4 | 3 | 3 | 4 | 4 | 4 | 22 | Survivor — but often reasoning/math heavy and ASC 606 basics well covered in training data |
| 5 | CRM platform specifics (Salesforce forecast-category mappings, SOQL, HubSpot API v3 objects/limits) | 3 | 4 | 4 | 5 | 4 | 3 | 23 | Survivor — product trivia, fast-changing docs; less "why it matters" for judges |
| 6 | Export-control/sanctions screening in deal qualification (OFAC, EAR country groups) | 4 | 4 | 5 | 4 | 3 | 2 | 22 | Survivor — rare in AE workflows; answers can need legal judgment |
| 7 | SaaS metrics definitions (NRR, GRR, magic number, Rule of 40, CAC payback) | 3 | 1 | 1 | 4 | 5 | 3 | — | Rejected — well known; mostly arithmetic |
| 8 | Sales methodology recall (MEDDICC, BANT, Challenger) | 2 | 1 | 2 | 2 | 5 | 3 | — | Rejected — no authoritative source; not objectively gradable |
| 9 | Incoterms 2020 / payment terms in international deals | 3 | 2 | 3 | 5 | 4 | 2 | — | Rejected — widely documented, likely >90% closed-book; ICC text paywalled |
| 10 | Agentic CRM pipeline-slip task (extend RevBench forecast task) | 5 | 4 | 1 | 3 | 1 | 5 | — | Rejected — needs agent/CRM infra; tests instruction-following not missing knowledge |

## Rationale
Outbound compliance is the exact failure Rox highlights (emails sent after a stop request or to the wrong
contact) and is a gap Revenue Bench does not cover: RevBench checks deal-folder fidelity, not knowledge of
external rules. The answers are short numbers/dates/letters pinned to regulator and provider pages, so the
grader is pure exact-match code and experts will agree on answers. The facts are niche, jurisdiction-specific
and partly post-2024, which should give mid-range closed-book scores, a large A-vs-B gap, and per-category
results telling model builders which rule sets they are missing.

## Runner-up
**SaaS quote tax & nexus** — given a deal (seller location, buyer state/country, product type, annual sales into
the state), output whether tax applies / registration is required / the reverse-charge treatment, cited to state
DOR pages, the Wayfair-era nexus thresholds and EU VAT Directive art. 196.
