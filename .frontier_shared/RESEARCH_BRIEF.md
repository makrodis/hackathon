# Research brief (Step 0) — Frontier AI Evals Hackathon, Cornell, 2026-12-05

HARD TIME CAP: 10 minutes. Write IDEA.md within 8 minutes even if imperfect. Do NOT build anything else.
Only read web pages; never sign up, log in, or submit anything.

HACKATHON THESIS (the idea must serve this):
"Building benchmarks about building better models. Models have enough intelligence but not enough
knowledge to execute some specific tasks." The eval must show a model fails a task because it is
MISSING SPECIFIC KNOWLEDGE, not because it can't reason, and point to what knowledge model builders
would need to add.

REQUIRED DESIGN every idea must fit: each task is a TEXT prompt with a short, strictly formatted,
objectively code-gradable answer (letter choice, number, exact token/ID, short list), run in 3 conditions:
 A) closed-book (task only), B) task + short reference passage (~100-250 words) containing the needed
 facts/procedure but NOT the answer itself (model must still apply it), C) task + unrelated passage of
 similar length. Headline = A-vs-B gap; C shows the gain is from knowledge, not extra context.
Every answer must be grounded in a PUBLIC CITABLE SOURCE (official doc, standard, statute, spec, RFC,
regulator page). Target: strong models score 0-90% closed-book (not ~0, not >90). Models are text LLMs
hosted on Modal (strong + weaker, e.g. a large and a small open-weights model). Build time left after
this step: ~2 hours for ~20-40 tasks, so tasks must be writable quickly from a few sources.

JUDGING CRITERIA (all tracks): 1) better than existing evals in the field, 2) expert-quality tasks with
answers experts agree on + why it matters, 3) trustworthy grader (code checks preferred), 4) results that
separate models, 5) clean standard rerunnable format.

YOUR JOB, for YOUR TRACK only:
1. Read your track page (URL below) for the track's framing, sponsor wishes and existing evals.
2. Brainstorm 10 candidate evals: a real task people do at work in this track's domain, where success
   depends on specific knowledge likely rare in training data (niche professional procedures, long-tail
   technical details, jurisdiction-specific rules, changes after typical training cutoffs (2025-2026
   spec/API/policy changes), or rarely-written "how it's actually done" knowledge).
3. Reject: already well-known benchmarks; mainly reasoning/math; not objectively gradable; needs audio/
   images/agents/live infra that can't be built in 2h (text-only knowledge tasks strongly preferred).
4. Score survivors 1-5 on: importance, novelty, thesis fit, objective gradability, feasibility (2h, text,
   public sources), fit with this track's judging/sponsor criteria. Pick the highest total. Also name the
   runner-up (fallback if the winner proves infeasible).
5. Write IDEA.md in your repo dir with: chosen idea (title + one paragraph), the knowledge categories the
   tasks will span (3-5, so we can report which kinds of knowledge give the biggest gaps), 3 example task
   sketches with the source each would cite, the full scoring table (all candidates incl. rejected with
   reason), a 3-sentence rationale, and the runner-up. Then `git add IDEA.md && git commit -m "Choose eval idea: <title>"`
   inside your repo (repo is already git-initialized; do not touch any other directory; never push).
6. Reply with: the chosen idea title, one-line summary, and runner-up title.
