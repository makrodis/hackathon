# IDEA — Design track (Lovable + Figma)

## Chosen idea: **SpecFluency — does the model know the design system it claims to follow?**

The track page says models "invent" colors, sizes and radii instead of using the system, and that
taste is hard to grade. SpecFluency grades one gradable slice of craft: **exact knowledge of the
published design-system and platform specs** that a designer or design engineer applies every day
(DTCG design-token format 2025.10, Tailwind CSS v4 / shadcn tokens used by Lovable-generated apps,
Material 3 token scales, Apple HIG metrics, WCAG 2.2 design thresholds). Each task is a short,
realistic work decision ("convert this v3 class list to v4 with identical visuals", "which token
JSON is valid under DTCG 2025.10", "does this 20x20 icon button with 2px gaps pass WCAG 2.2 AA?")
with a code-gradable answer (letter, number, exact token string, or short list). Condition B gives
the relevant ~150-word excerpt of the spec (the rule, not the answer); condition C gives an
equal-length excerpt from an unrelated spec section. A large A-vs-B gap shows the model *can* apply
the rule but lacks the fact — exactly the knowledge (esp. 2025 spec changes) model builders need to
add. Results per category tell builders whether the gap is "stale post-cutoff spec", "long-tail
numeric token", or "threshold rule".

## Knowledge categories (report gaps per category)
1. **Post-cutoff spec changes** — DTCG Format/Color Module 2025.10 (stable Oct 2025: color `$value`
   is an object with `colorSpace`/`components`, not a hex string), Tailwind v4 renames.
2. **Framework token conventions used by AI app builders** — Tailwind v4 utilities/`@theme`
   variables, shadcn/ui v4 CSS variables (Lovable's default stack).
3. **Platform design-system numeric tokens** — Material 3 shape/type/elevation scales, Apple HIG
   minimum targets, default Dynamic Type sizes.
4. **Accessibility design thresholds** — WCAG 2.2 target size (2.5.8), text spacing (1.4.12),
   non-text contrast (1.4.11), focus appearance (2.4.13), large-text definition.
5. (optional) **Figma data model specifics** — Plugin API enum values (e.g. `layoutSizingHorizontal`
   = `FIXED|HUG|FILL`), variable resolved types.

## Example task sketches
1. **DTCG 2025.10 (letter choice).** "Which `$value` is valid for a `$type: color` token under the
   DTCG Color Module 2025.10? A) `"#ff00ff"` B) `{"colorSpace":"srgb","components":[1,0,1]}`
   C) `{"r":255,"g":0,"b":255}` D) `"rgb(255 0 255)"`" → **B**.
   Source: https://www.designtokens.org/TR/2025.10/color/ §4.1 (verified: `colorSpace` and
   `components` required; `hex` only an optional fallback).
2. **Tailwind v3→v4 (exact token list).** "Rewrite `shadow-sm rounded-sm outline-none ring` for
   Tailwind v4 so it renders identically to v3. Answer as space-separated classes." →
   `shadow-xs rounded-xs outline-hidden ring-3`. Source: https://tailwindcss.com/docs/upgrade-guide
   ("Renamed utilities", "Default ring width change"). Grader: set equality on tokens.
3. **WCAG 2.2 (letter + number).** "Your icon buttons are 20x20 CSS px in a row with 2 px gaps and no
   equivalent larger control. Under SC 2.5.8 (AA): A) pass B) fail. Also give the minimum target
   size in CSS px." → **B, 24** (24-px-diameter circles centered on each target would overlap).
   Source: https://www.w3.org/TR/WCAG22/#target-size-minimum.
   (Bonus M3 item: "Material 3 shape token `corner.large` radius in dp?" → 16. Source:
   https://m3.material.io/styles/shape/corner-radius-scale.)

## Scoring table (1-5; Imp=importance, Nov=novelty, Thesis=thesis fit, Grad=objective gradability, Feas=2h feasibility, Track=track/sponsor fit)

| # | Candidate | Imp | Nov | Thesis | Grad | Feas | Track | Total | Verdict |
|---|-----------|-----|-----|--------|------|------|-------|-------|---------|
| 1 | **SpecFluency: design-system & platform spec knowledge (DTCG 2025.10, Tailwind v4/shadcn, M3, HIG, WCAG 2.2)** | 5 | 4 | 5 | 5 | 5 | 5 | **29** | **Chosen** |
| 2 | WCAG 2.2 design-review pass/fail on text-described UI specs | 5 | 3 | 5 | 5 | 5 | 4 | 27 | **Runner-up** (AIMAC covers a11y via generation, not knowledge) |
| 3 | DTCG 2025.10 token-format-only validity eval | 4 | 5 | 5 | 5 | 5 | 4 | 28 | Folded into #1 (too narrow alone; ~1 source) |
| 4 | Tailwind v4 / shadcn migration knowledge (Lovable stack) | 4 | 4 | 5 | 5 | 5 | 5 | 28 | Folded into #1; overlaps Coding track if alone |
| 5 | Figma Plugin/REST API exact field & enum knowledge | 3 | 4 | 5 | 5 | 4 | 4 | 25 | Folded in as optional category (more dev than design) |
| 6 | Print production specs (bleed, TAC limits, PDF/X, FOGRA) | 3 | 4 | 5 | 5 | 3 | 2 | 22 | Rejected: ISO sources paywalled; off-track for Lovable/Figma |
| 7 | OpenType feature tags / CSS typography (`tnum`, `case`, `text-wrap: pretty`) | 3 | 3 | 4 | 5 | 5 | 3 | 23 | Rejected as standalone; fair game as a few items |
| 8 | Color-contrast / OKLCH conversion computation | 3 | 2 | 1 | 5 | 5 | 3 | 19 | Rejected: mainly math/reasoning, not knowledge |
| 9 | Blind taste ranking of generated pages (UI-Bench style) | 4 | 2 | 1 | 1 | 2 | 5 | 15 | Rejected: not code-gradable, needs raters, exists (UI-Bench, Design Arena) |
| 10 | Hidden-fault critique of screenshots (ScreenProof style) | 4 | 2 | 2 | 3 | 1 | 4 | 16 | Rejected: needs images; exists (ScreenProof) |
| 11 | Brand-guideline facts (logo clear space of famous brands) | 2 | 3 | 4 | 4 | 3 | 2 | 18 | Rejected: trivia, sources inconsistent, low importance |

## Rationale
Every existing design eval on the track page (Design Arena, UI-Bench, VAB, AIMAC) grades *outputs*
by votes or audits, so none can say *why* a model invents off-system values; SpecFluency isolates
the knowledge cause with an A/B/C design and exact, code-checked answers taken from official specs.
It mixes post-cutoff changes (DTCG 2025.10, Tailwind v4) that should score low closed-book with
long-standing tokens (M3, HIG, WCAG) that should score mid-to-high, so closed-book accuracy should
land in the 0-90% band and separate large from small models. It needs only ~5 public spec pages,
so 20-40 items fit in 2 hours, and it speaks directly to Lovable (Tailwind/shadcn stack) and Figma
(tokens/variables, the design-system bench idea).

## Runner-up
**WCAG 2.2 Design-Review Thresholds** — text-described UI specs (sizes, gaps, colors, spacing, focus
styles) graded pass/fail + failing SC number, with the SC text as the condition-B passage. Source:
https://www.w3.org/TR/WCAG22/ and Understanding docs.
