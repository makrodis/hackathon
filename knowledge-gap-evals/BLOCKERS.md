# Blockers (things only the team can do)

| # | Blocker | Blocks | What to do | Status |
|---|---|---|---|---|
| 1 | Modal Model API access: Proxy Token + Model API URLs | All real runs | Done: token allowed for env `hack`, 4 Model APIs live | resolved 15:20 |
| 2 | Modal docs: "Credits included with your plan cannot be used for Model API usage" (modal.com/docs/guide/model-api-pricing). Unclear whether the $250 hackathon credit covers Model APIs | Spend | Check the portal Credits page / ask organizers; if not covered, the per-token cost of our runs is small (estimated in STATUS.md) | open question |
| 3 | portal.frontieraievals.com (Schedule, Guide, Tracks and prizes, Submission, Credits) requires email-code sign-in; Devin could not read it | Verifying credential steps against the Guide/Credits pages | Sign in yourself and share screenshots or text of Guide + Credits | open |
| 4 | Public GitHub repo (submission requires one) | Submission | Repo is `makrodis/hackathon`; Devin makes it public after a final secret scan (D12) | in progress |
| 5 | Demo video upload (YouTube unlisted / Loom / Drive) | Submission | `demo/demo.mp4` (2 min or less) is in the repo; you upload it and paste the link | needs you |
| 6 | Valkyrie (optional: submission field is optional) | Hosted re-run on Vals platform | See "Valkyrie" below | optional |

## Modal (needed now)
1. Submit the hackathon credit form (what we're working on: "hackathon") so credits land in the team workspace.
2. Open https://modal.com/model-apis (Dashboard -> Model APIs) and create a Model API for each of:
   strong `Kimi K3.1 Pro`, mid `DeepSeek V4.1 Flash`, weak `GLM 5.3 Flash`.
   When asked, create a Proxy Token (or Dashboard -> Settings -> Proxy Auth Tokens). CLI alternative:
   `modal endpoint create --shared --model <model-id>`.
3. From each Model API's request example, copy the service URL and the model name.
4. Put them in `knowledge-gap-evals/.env` (gitignored; never in chat):
   ```
   MODAL_PROXY_TOKEN_ID=wk-...
   MODAL_PROXY_TOKEN_SECRET=ws-...
   MODAL_URL_STRONG=https://...   MODAL_MODEL_STRONG=<model name>
   MODAL_URL_MID=https://...      MODAL_MODEL_MID=<model name>
   MODAL_URL_WEAK=https://...     MODAL_MODEL_WEAK=<model name>
   ```
5. Check (prints model ids only):
   `set -a; . ./.env; set +a; curl -s "$MODAL_URL_STRONG/v1/models" -H "Authorization: Bearer $MODAL_PROXY_TOKEN_ID.$MODAL_PROXY_TOKEN_SECRET" | head -c 300`

## Valkyrie (optional)
1. `uv tool install valkyrie-cli` then `valk login` (browser, sign in with the registration email).
2. One teammate: `valk org create <team-id>`, then invite the others; others: `valk org accept ORG_ID`.
3. `valk org list` should show the team with `*`; if not, `valk org use ORG_ID`.
4. Headless key: `valkyrie token create hackathon --expires-in-days 7` -> save as `VALKYRIE_API_KEY` (and `VALKYRIE_ORG_ID`) in `.env`.
5. Connect Modal per the Valkyrie "Set up Modal" docs page (docs.valkyrie.vals.ai).
