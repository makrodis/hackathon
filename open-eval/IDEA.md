# IDEA: RuleShift — do models know the professional rules that changed in 2025-2026?

Track: Open (all sponsors). Step 0 output, written under the 10-minute cap.

## Chosen idea

**RuleShift: a stale-knowledge eval of professional rules that changed in 2025-2026.**
Accountants, medical coders, benefits counselors and payroll staff do work every day that
depends on exact figures and codes that change every year: the 2026 standard deduction
after the One Big Beautiful Bill Act, the new FY2026 ICD-10-CM codes, the 2026 Social
Security wage base, the 2026 Medicare Part B deductible, the new state minimum wages that
took effect 1 Jan 2026. A model that reasons well but carries 2024 figures gives a
confident, well-argued, wrong answer. Each task is a short work prompt with one numeric or
exact-token answer (a dollar amount, a code, a letter choice), grounded in an official
source (IRS Revenue Procedure, CMS addenda, SSA fact sheet, state labor department page).
Most tasks need one step of applying the rule (for example base deduction plus the age-65
add-on, or picking the right new code from a short index excerpt), so condition B (the
official passage without the final answer) still tests use, not copying. The distinctive
grader feature: for every task we also record the **stale answer** (the value under the
prior-year rule), so the code grader sorts each wrong answer into "stale" (the model knew
the old rule), "hallucinated" (matches neither) or "correct". That tells model builders
exactly what is missing: fresh knowledge, not reasoning. To keep closed-book scores off
the floor, about a third of the items are long-tail rules that did *not* change recently
(control items), which shows how much of the gap is due to recency and how much to rarity.

## Knowledge categories (reported separately)

1. **Federal tax parameters, post-OBBBA** (IRS Rev. Proc. 2025-32, OBBBA provisions: standard deduction, SALT cap, senior deduction, brackets, contribution limits).
2. **Medical coding updates** (CMS FY2026 ICD-10-CM tabular/index addenda and Official Guidelines; new codes effective 1 Oct 2025).
3. **Social insurance / benefits parameters** (SSA 2026 COLA, wage base, earnings-test limits; CMS 2026 Medicare Part B premium and deductible).
4. **Jurisdiction-specific labor rules** (state minimum wages and thresholds effective 1 Jan 2026, from state labor department pages / US DOL state table).
5. **Long-tail stable rules (control)**: older niche rules in the same domains that did not change, to separate "rare" from "recent".

## Example task sketches

1. *Tax (apply).* "A single filer, age 67, not blind, takes the standard deduction for tax year 2026 and is not claimed as a dependent. What is the total standard deduction, excluding the separate OBBBA senior deduction? Answer as an integer dollar amount." Gold: 16,100 + 2,050 = **18,150**, stale (2025 pre-OBBBA figures) recorded separately. Source: IRS Rev. Proc. 2025-32, sec. 4 (standard deduction table and additional amount). Passage B quotes the base amounts and add-on rule; the model must add them.
2. *Social insurance (apply).* "An employee earns $200,000 in wages in 2026 from one employer. How much Social Security (OASDI) tax is withheld from the employee? Answer in dollars, rounded to cents." Gold: 6.2% x $184,500 = **11,439.00**; stale (2025 base $176,100) = 10,918.20. Source: SSA "2026 Social Security Changes" fact sheet / SSA contribution and benefit base page.
3. *Medical coding (exact token).* "Under FY2026 ICD-10-CM, which code reports [condition added in the FY2026 addenda]? Answer with the code only." Gold: the new code from the CMS FY2026 tabular addenda; stale: the less specific pre-FY2026 code. Source: CMS "2026 ICD-10-CM" files (addenda + Official Guidelines FY2026). Passage B gives the relevant index/tabular excerpt including neighboring codes so the model must pick.

(All figures above to be re-checked against the cited source during build; any item whose
gold answer is not stated or derivable from the cited page is dropped.)

## Scoring table (1-5; Imp = importance, Nov = novelty, Thesis = thesis fit, Grade = objective gradability, Feas = 2h feasibility, Track = fit with Open-track judging)

| # | Candidate | Imp | Nov | Thesis | Grade | Feas | Track | Total | Status |
|---|---|---|---|---|---|---|---|---|---|
| 1 | **RuleShift: 2025-26 professional rule changes, stale-vs-hallucinated grading** | 5 | 5 | 5 | 5 | 4 | 5 | **29** | **Chosen** |
| 2 | ICD-10-CM / CPT coding with Official Guidelines (coding only) | 5 | 3 | 5 | 5 | 4 | 4 | 26 | **Runner-up** |
| 3 | Access-to-justice jurisdiction facts (state small-claims limits, eviction notice periods, filing deadlines) | 5 | 4 | 5 | 4 | 4 | 4 | 26 | Close third; some state pages ambiguous, overlaps Vals A2J |
| 4 | Hazmat shipping (49 CFR 172.101 UN numbers, hazard classes, packing groups) | 4 | 4 | 5 | 5 | 4 | 3 | 25 | Strong but narrower audience |
| 5 | NEB enzyme lab specifics (buffer activity %, heat-inactivation temps) | 3 | 3 | 4 | 5 | 4 | 3 | 22 | Overlaps LABBench2 |
| 6 | 2026 US tax parameters only | 4 | 2 | 5 | 5 | 5 | 3 | 24 | Overlaps TaxCalcBench; folded into #1 |
| 7 | Library/API changes in 2025-26 releases (Python 3.14, etc.) | 4 | 3 | 5 | 4 | 4 | 3 | 23 | Crowded (many code-knowledge evals) |
| 8 | FAA 14 CFR operational rules (fuel reserves, currency) | 3 | 2 | 4 | 5 | 4 | 2 | 20 | Rejected: models already know most (>90% likely) |
| 9 | NEC electrical code ampacity tables | 4 | 4 | 5 | 5 | 2 | 3 | 23 | Rejected: NFPA text needs login, not freely citable |
| 10 | Turing-test / creative-writing style eval | 3 | 2 | 1 | 1 | 2 | 3 | 12 | Rejected: not knowledge-gap, not code-gradable |

## Rationale

RuleShift fits the thesis directly: the tasks need little reasoning, the figures sit in
public official documents, and a model fails only because it lacks (or holds an outdated
copy of) a specific fact, which the A-vs-B gap and the stale-answer classification show
from two sides. It matches the Open track's call for a gap experts "always suspected" (every
accountant and coder knows models quote last year's numbers) and adds something no existing
eval reports: what share of errors are stale versus invented, per knowledge category. It can
be built in 2 hours from about six official sources, every answer is a number or code checked
by exact match, and the mix of recent and stable long-tail items keeps closed-book scores in
the 0-90% band and should separate large models from small ones.

## Runner-up

**ICD-10-CM coding with Official Guidelines**: exact-code answers from CMS FY2026 files,
same three conditions. Use it if the multi-domain sourcing for RuleShift proves too slow; it
is category 2 of RuleShift expanded on its own.
