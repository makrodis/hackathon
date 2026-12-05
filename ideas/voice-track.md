# IDEA: ReadBack — the knowledge a voice agent needs to say and hear the one word that matters

## Chosen idea
**ReadBack** is a text-only benchmark of the rare, standards-defined knowledge a voice agent or
telephony professional needs so that a code, name or instruction survives a phone call. The track page
points out that calls fail on "the one word that matters" (a booking code read back wrong), and
VoiceCodeBench / the AA TTS pronunciation test only check whether the *audio pipeline* gets codes right.
ReadBack checks whether the *model brain* knows the conventions: national spelling alphabets (e.g. the
city-based German DIN 5009:2022 that replaced the 1950s name list, Italian city alphabet, ITU maritime
figure words "Nadazero/Unaone…"), ICAO radiotelephony number rules, SSML/TTS markup limits, SIP/DTMF/
STIR-SHAKEN signaling facts, and call-compliance rules (TCPA calling hours, the FCC's 2024 ruling that AI
voices are "artificial" under the TCPA). Each item is a work task ("Spell booking code CQ7X to a German
caller per DIN 5009:2022, output the words comma-separated") with an exact-match answer, run closed-book (A),
with a 100–250-word reference passage that states the rule but not the answer (B), and with an unrelated
passage (C). The A–B gap per category tells model builders which voice/telephony knowledge to add.

## Knowledge categories (5)
1. **National & professional spelling alphabets** — DIN 5009:2022 (DE), ÖNORM A 1081 (AT), Italian
   city alphabet, ITU-R RR Appendix 14 figure code words, ICAO alphabet (control: NATO should be ~100%).
2. **Radiotelephony number/phraseology conventions** — ICAO Annex 10 Vol II / Doc 9432 digit
   pronunciation ("tree", "fife", "niner"), how altitudes, headings, frequencies, flight levels are spoken.
3. **SSML / TTS markup specifics** — W3C SSML 1.1 element/attribute values (`say-as`, `break`, `prosody`),
   vendor limits (ElevenLabs break-tag max duration & which models support `<phoneme>`, Amazon Polly
   `say-as interpret-as` values).
4. **Telephony signaling standards** — SIP response codes (RFC 3261/6665), DTMF frequency pairs (ITU-T Q.23),
   E.164 max length, STIR/SHAKEN attestation levels A/B/C (ATIS-1000074).
5. **Call-handling compliance** — TCPA calling hours (47 CFR 64.1200(c)(1)), FCC Feb-2024 AI-voice
   declaratory ruling (FCC 24-17), state all-party recording-consent rules, EU AI Act Art. 50 disclosure.

## Example task sketches
1. *Spelling (exact list).* "A Berlin caller asks you to spell reservation code `CQ7Y` using the current
   German standard spelling alphabet (DIN 5009:2022). Output only the words for the letters, comma-separated."
   Answer: `Chemnitz, Quickborn, sieben, Ypsilon`-style list (letters graded token-exact; verify each word
   against source). Source: DIN press release / DIN 5009:2022 table (din.de; mirrored in Wikipedia
   "Buchstabiertafel" with citation). Closed-book models likely give the old "Cäsar, Quelle, Ypsilon" list.
2. *Telephony (exact integer).* "Your SIP trunk returns a final response when the callee's phone
   rejects the call because the user explicitly declined it everywhere. Give the SIP status code."
   Answer: `603`. Source: RFC 3261 §21.6.2 (603 Decline). Reference passage lists 4xx/6xx semantics but
   the task needs choosing between 486/487/603/480.
3. *Compliance (letter choice).* "An outbound AI-voice reminder campaign to US consumer cell phones,
   no prior express consent. Which is correct under the FCC's Feb-2024 ruling? A) allowed if voice is
   AI-generated not prerecorded B) treated as artificial/prerecorded voice, needs prior express consent
   C) only restricted after 9pm D) exempt if disclosure given." Answer: `B`. Source: FCC Declaratory
   Ruling FCC 24-17 (CG Docket 23-362), 47 U.S.C. 227(b)(1).

## Scoring table (1–5; Imp=importance, Nov=novelty, Thesis, Grade=objective gradability, Feas=2h text feasibility, Track=track/sponsor fit)
| # | Candidate | Imp | Nov | Thesis | Grade | Feas | Track | Total | Verdict |
|---|-----------|-----|-----|--------|-------|------|-------|-------|---------|
| 1 | **ReadBack: voice-agent standards knowledge (spelling alphabets + RT phraseology + SSML + SIP + compliance)** | 5 | 4 | 5 | 5 | 4 | 5 | **28** | **WINNER** |
| 2 | Voice call-compliance only (TCPA, FCC AI-voice, recording consent, EU AI Act Art. 50) | 5 | 4 | 5 | 4 | 4 | 3 | 25 | Runner-up |
| 3 | National spelling alphabets only (DIN 5009:2022, ÖNORM, Italian, ITU figure words) | 4 | 5 | 5 | 5 | 5 | 4 | 28 (narrow) | Folded into #1 as category 1; alone too narrow for 20–40 varied items |
| 4 | SSML/TTS markup spec + vendor (ElevenLabs/Polly) limits | 4 | 4 | 4 | 5 | 4 | 5 | 26 | Folded into #1; vendor docs change often (risk of disputed answers) |
| 5 | Telephony signaling (SIP codes, DTMF, E.164, STIR/SHAKEN) | 3 | 3 | 4 | 5 | 5 | 3 | 23 | Folded into #1; partly well-known (SIP 404/486 likely >90%) |
| 6 | ICAO/ATC radiotelephony phraseology for read-backs | 3 | 3 | 4 | 4 | 4 | 3 | 21 | Folded into #1; FAA/ICAO basics heavily in training data |
| 7 | Pronunciation of niche proper names (place/brand names → IPA/ARPAbet) | 4 | 3 | 4 | 2 | 2 | 5 | 20 | Rejected: IPA exact-match grading is contested; few authoritative public sources |
| 8 | Emergency-call (911/112) handling rules: Kari's Law, RAY BAUM's dispatchable location, NENA | 4 | 4 | 4 | 4 | 3 | 3 | 22 | Rejected as standalone: few objectively gradable items in 2h; may borrow 1–2 items |
| 9 | Hesitant-consent detection from transcripts | 5 | 2 | 1 | 3 | 4 | 5 | 20 | Rejected: tests judgment/reasoning + needs audio prosody; overlaps Hume VoiceEQ |
| 10 | Locale spoken-number normalization (FR "quatre-vingt-dix", UK "double five", Indian lakh/crore) | 3 | 3 | 3 | 4 | 4 | 4 | 21 | Rejected: mostly known to strong models (>90%) / partly reasoning |
| 11 | WER/ASR metric computation | 2 | 1 | 1 | 5 | 5 | 2 | 16 | Rejected: math/reasoning, not missing knowledge |

## Rationale
ReadBack directly targets the track's stated failure mode — the one code or word that must be exact on a
call — but isolates the knowledge side, which no listed eval (τ-Voice, VoiceCodeBench, AA TTS, EVA-Bench)
measures. Every answer is an exact token, number or letter grounded in a public standard (DIN, ITU RR,
ICAO Annex 10, W3C SSML, RFC 3261, 47 CFR, FCC 24-17), so grading is pure code and the A/B/C design cleanly
shows that gains come from the missing fact. Mixing well-known controls (NATO, SIP 404) with long-tail and
recently changed facts (DIN 5009:2022, FCC 2024 AI-voice ruling, ElevenLabs tag limits) should put strong
models in the 30–80% closed-book band and separate large vs small models by category.

## Runner-up
**Voice Call-Compliance Knowledge** — jurisdiction-specific rules a voice agent must follow when placing or
recording calls (TCPA hours/consent, FCC AI-voice ruling, all-party consent states, EU AI Act disclosure).
