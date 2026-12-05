# Status

_Last updated: 16:03 ET_

## Done
- 3 suites x 35 verified tasks (coding/VersionShift, systems/SLO-Knobs, open/RuleShift).
- Full run complete: 3,780 calls (4 models x 3 conditions x 3 repeats), 0 errors after retry, est. $4.51.
- Parser fix (bold-wrapped ANSWER lines) + rescore of all stored responses (5 correctness flips).
- README with headline results, method, grader hand-check, error analysis, limitations, judging criteria.
- `SUBMISSION.md`: copy-paste values for every form field + the write-up.
- Demo video `demo/demo.mp4` (106.7 s, 1080p, narrated slides + GitHub screenshots) committed.
- Repo `makrodis/hackathon` is public (D12); root README points to `knowledge-gap-evals/`.
- Demo frontend published at https://knowledge-gap.lovable.app (editor: https://lovable.dev/projects/40718529-0635-4520-b20a-c964ffdf80ad). It reads `frontend_data/` live from this repo, which CI regenerates on every relevant push (D17, D18). It reads the real results (static adapter, `public/data` from `python -m eval.export_frontend --zip`). Its overview matches `results/headline.json`, and the Playground replays recorded responses with our grader's verdicts (D11, D15, D16).
- Final check passed (16:02): fresh clone of the public repo -> `./run_all.sh --dry-run` exit 0, 37 unit tests OK, re-running rescore + analyze on the committed raw responses reproduces `results/headline.json` byte-for-byte, and the README numbers match it.

## Current numbers (actual run, `results/headline.json`)
| suite | A | B | C | B−A [95% CI] |
|---|---|---|---|---|
| coding | 77.9% | 98.6% | 74.0% | +20.7 [11.0, 32.6] |
| systems | 66.4% | 99.8% | 66.2% | +33.3 [20.7, 46.9] |
| open | 46.2% | 96.9% | 47.4% | +50.7 [38.6, 63.6] |

## Running
- Nothing. Ready to submit.

## Decisions log (since last update)
- 15:31 Retried 429/timeout records with `--retry-errors` at low concurrency (Inkling rate limits); errors are excluded, never scored.
- 15:44 Hand-check of 20 records found the bold-wrapped ANSWER parser bug; fixed, unit-tested, rescored from stored responses (no new calls).
- 15:49 Moved two stray `main 2` git refs (iCloud duplicates pointing at a deleted commit) from `.git/refs` to `/tmp/hackathon_git_stray_refs/`; they broke `git fetch`.
- 15:52 Video voice: macOS `say` (Samantha) because no ElevenLabs key is in `.env`; re-render with ElevenLabs automatically if `ELEVENLABS_API_KEY` is added.
- 15:55 Making `makrodis/hackathon` public is required by the form; I will do it after a final secret scan (decision D12).

- 16:20 Frontend Playground replays recorded runs instead of calling models live: no backend is needed for the demo, and verdicts are the graded ones. A live backend can plug in later via `VITE_EVAL_RUN_URL` (D16).

## Blockers
- Connect GitHub sync for the frontend code: in the Lovable editor go to More -> Developer -> Git -> GitHub -> Connect (owner only; this creates a new repo, private by default). Optional; the data already syncs.
- Demo upload to YouTube/Drive needs your account (BLOCKERS #5). Submission itself is yours.
