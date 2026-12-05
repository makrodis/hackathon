# RuleShift: do models know the professional rules that changed in 2025-2026?

## What it measures

Accountants, payroll staff, benefits counselors and medical coders use exact figures
and codes that change every year: tax brackets, wage bases, Medicare deductibles,
minimum wages, ICD-10-CM codes. RuleShift asks whether a model has the **current**
figure or code and can use it in a short work task. A model that reasons well but
holds last year's numbers gives a confident, well-argued, wrong answer.

There are 35 tasks. Each is a realistic work prompt with one answer that code can
grade: a dollar amount, a count, or an ICD-10-CM code. In almost every task the model
has to *apply* the rule, for example:

- run a taxable income through the brackets;
- compute an earnings-test withholding;
- work out a premium-tier outcome;
- build a code from a subcategory and laterality digit.

So the reference passage in condition B gives the rule, not the answer.

**Stale-answer grading.** Every task on a changed rule also records `stale_answer`:
what the same calculation gives under the prior-year or pre-change rule. This lets the
grader sort each wrong answer into one of three groups:

- **stale**: the model applied an outdated rule correctly;
- **hallucinated**: the answer matches neither the current nor the old rule;
- **correct**.

"Stale" points to missing *fresh* knowledge rather than missing reasoning. Unchanged-rule
controls have no stale answer and carry the tag `unchanged-control` in `notes`.

**Snapshot date.** The suite was built on 2026-12-05. "Current" means the rule in
force or officially announced on that date. That includes 2027 figures that IRS, SSA,
CMS and the states published in October and November 2026.

## Why existing evals miss it

- **Tax evals.** Benchmarks such as TaxCalcBench test computing a whole return under a
  fixed tax year's rules. They do not test whether the model knows *which* year's
  parameters apply, or whether it has the newest ones.
- **Legal and access-to-justice evals** (for example Vals AI's legal benchmarks) and
  **domain QA sets** (MedQA-style medical exams, LABBench-style lab knowledge) mostly
  test stable knowledge. Their items rarely track annual parameter updates.
- **Medical coding benchmarks** that exist mostly test code lookup on older code sets.

None of these report what share of a model's errors are *stale* versus *invented*.
RuleShift reports that for each knowledge category. It also includes unchanged long-tail
rules, which separate "the model never learned this niche rule" (rarity) from "the model
learned last year's value" (recency).

## Knowledge categories

| category | n | what it covers |
|---|---|---|
| `federal_tax` | 9 | Changes in IRS Rev. Proc. 2025-32 (TY2026) and Rev. Proc. 2026-35 (TY2027); OBBBA provisions: SALT cap phase-down, enhanced senior deduction, 1099-NEC threshold of $2,000, qualified-overtime deduction; 2027 401(k) limits; 2026 mileage rate |
| `social_insurance` | 8 | SSA 2027 determinations: wage base, earnings test, quarter of coverage, trial work period. CMS 2026/2027 Medicare: Part A inpatient and SNF cost-sharing, Part B deductible, IRMAA threshold |
| `medical_coding` | 5 | New ICD-10-CM codes in FY2026 (E11.A, G35.A) and FY2027 (M67.A0-, I49.82, J34.830) |
| `state_labor` | 4 | WA 2027 exempt-salary multiplier, CA 2027 minimum wage with daily overtime, FL tipped wage after the $15 step (no Jan 2027 increase), NY 2027 rate frozen by the off-ramp |
| `stable_control` | 9 | Long-tail rules that did not change: Lifetime Learning Credit phase-out, Additional Medicare Tax withholding, NIIT, FUTA, de minimis safe harbor, capital-loss limit, CA double time, Gustilo 7th character, I13 combination coding |

In total, 25 tasks are on changed rules and carry a stale answer. The other 10 are
unchanged-rule controls: the 9 `stable_control` tasks plus open-028 (NY), whose rate was
frozen for 2027. NY is a deliberate trap for models that assume an inflation increase.

## Example tasks (one per category)

- **federal_tax (open-014).** A MFJ couple, both 68, has MAGI of $170,000 in 2026. What is
  their enhanced deduction for seniors?
  - Gold: **9,600**. Following Schedule 1-A, each spouse's $6,000 is reduced by 6% of the
    $20,000 excess.
  - Stale: **0**, because the deduction did not exist before OBBBA.
  - A common wrong answer is 10,800 (reducing $12,000 only once).
- **social_insurance (open-005).** A beneficiary aged 64 earns $40,000 in 2027. How much
  is withheld under the retirement earnings test?
  - Gold: **7,220**, from (40,000 − 12 × 2,130) / 2.
  - Stale (2026 exempt amount): 7,760.
- **medical_coding (open-008).** Plantar fasciitis, left foot, date of service
  2026-11-12.
  - Gold: **M67.A02**, a new code in FY2027.
  - Stale: M72.2, which was deleted on 2026-10-01.
- **state_labor (open-010).** A WA employer with 120 staff pays an exempt manager $85,000.
  What is the minimum raise needed on 2027-01-01?
  - Gold: **7,196**, from 2.5 × $17.73 × 2,080.
  - Stale: 0, because under the 2026 rule (2.25 × $17.13) no raise is needed.
- **stable_control (open-029).** An employee has $260,000 of wages and files MFJ. How much
  Additional Medicare Tax does the employer withhold?
  - Gold: **540**. The $200,000 withholding threshold applies regardless of filing status.

## How answers were sourced and verified

1. **Sources.** Every figure comes from an official primary source, which we opened
   ourselves:
   - IRS news releases, revenue procedures, forms and topics;
   - SSA's *Cost-of-Living Increase and Other Determinations for 2027* (Federal Register,
     GPO copy);
   - the CMS fact sheet, MLN Matters MM14683 and the Part B Federal Register notice;
   - CMS FY2027 ICD-10-CM addenda, code-description and conversion-table files, plus the
     FY2027 Official Guidelines;
   - WA L&I, CA DIR, NY DOL, and the Florida Constitution (via flsenate.gov).

   The draft dollar figures in IDEA.md were written from memory. We did not use them;
   every gold was recomputed from the source. Stale answers for ICD-10-CM come from the
   CMS conversion table's "previous code" column.
2. **Passages.** Reference passages are paraphrases of 86-136 words. They state the rule
   and the parameters, never the final number or code. The harness leak check passes on
   all 35.
3. **Independent verification.** A separate `claude -p` verifier received only the
   question, the answer type and the source URL. It did not see the gold, the passage or
   the notes. It re-derived each answer from the official source, and **35/35 agree**.
   - Raw transcripts are in `verification_raw/` and results in `verification.jsonl`.
   - Coding items and PDF-only sources were re-run with permission to download and
     extract the official files.
   - open-014 disagreed on the first pass: the verifier could not read the PDF and
     reduced the $12,000 only once, from memory. It agreed once it followed the form's
     lines.
4. **Build scripts.** These are in `tools/`: task definitions `t1.py`/`t2.py`, the
   control pool, the builder, the verifier prompt maker and the parser.

## Known limitations

- **Time-sensitive by design.** The golds are correct as of 2026-12-05. When a future
  figure is published, today's gold becomes a stale answer. Some figures could still
  change before they take effect, for example the NY March 2027 proposal or later 2027
  legislation. Each prompt states the date or tax year it uses.
- **US-only and English-only.** All 4 jurisdictions are US states. The coding category
  is ICD-10-CM only (no CPT, which is licensed).
- **Small categories.** `state_labor` (4) and `medical_coding` (5) are small, so their
  per-category scores are noisy.
- **Single verifier.** Verification used one model family, not a credentialed CPA or
  CCS coder. Agreement shows the answer can be derived from the source, not that a human
  expert signed off.
- **Stale answers are a choice.** "Stale" means the immediately preceding year's rule,
  or the pre-OBBBA rule for new OBBBA provisions. A model holding a figure two years old
  will be scored as "hallucinated", not "stale".
- **Guessable count tasks.** Some answers are small integers (open-017, -019, -020), so
  chance accuracy is above zero.
- **Unchanged control mislabelled as state_labor.** open-028 (NY) is an unchanged-rule
  control but is filed under `state_labor`. Per-category tables should read its `notes`
  tag.
