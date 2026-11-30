# Morning synth YouTube hunt: 2026-11-30

Mode: compact library (fold-in). Both new skills passed `quality_check_skill.py` (clean) and `novelty_check_skill.py` (NOVEL, best overlap 0.063 / 0.062), folded with `pipeline/compact/fold_in.py`. LIBRARY.json 308 -> 310 (merge_log batch `2026-11-30-morning-hunt`); `mcp-publish/index.json` refreshed (33 skills), aliases updated. 11-28/29 runs added no hunt entries (sync only). Transcripts: YouTube-provided captions only, pulled with yt-dlp (`en-orig` auto-captions), converted by `batches/work-2026-11-30/vtt2raw.py`; no ASR. The pipeline fetcher was rate-limited on the carry-over, so direct yt-dlp was used.

Fetches: 6 tried, 5 transcripts, 1 rate-limited (W7EK9Y7io88, carry-over).

## Folded in (2)
| video | skill id | cluster | goal |
|---|---|---|---|
| B_Vc694xk0E | hybrid-explosion-impact-sine-plus-noise-distorted-reverb-before-distortion-pitch-down-tail-layer-mono-transient | risers-impacts-transition-fx | **Hybrid cinematic impact gap.** Sine + white noise distorted together, LP/compress/low boost, Haas delay for width, one-shot level envelope played very low, reverb BEFORE heavy distortion (distorted reverb = body), EQ + compressor into soft clip, pitched-down duplicate for the tail, optional OTT debris layer, mono transient over the stereo tail. |
| 3KHYguJIz48 (carry-over) | ambient-track-outline-first-section-bar-map-track-role-bar-ranges-subtraction-method-handoff-sequences-breakdown-only-sfx | arrangement-ambient-cinematic-score | **Ambient structure.** Outline first (G minor, 75 BPM, 88 bars): section start bars, per-track bar ranges + role note; full-length MIDI then subtraction method; two 1/8 arp sequences with dotted-1/8 ping-pong that hand off; short kick + 2-bar clip; tempo-stretched top loops with smooth filter/pan automation; scale-locked SFX only in the breakdown. Promo apps/presets stripped to the generic method. |

Matt's preferences: one envelope hit per impact, no crackle/rapid clicks; pitch-down layer is a fixed transposition; arps fixed-rate, no random order; kick bar range starts by bar 8 (added; source silent).

## Rejected (3), notes in distilled/<id>/REJECTED.md
- hkJsTCQb00I: crunchy impacts; plugin stacks without settings, crushed/clicky textures, randomize; covered by today's explosion fold.
- rGw-33NRn_Q: kitchen-recording sub boom; plugin-name list, no settings, Patreon pitch.
- ZdKxOsK4nQ8: Serum flanger/phaser/chorus explainer; static-phaser trick already in pad-phaser cluster.

Skipped at triage: KfG05aJ4yn8, SY-BnLQNwOc, L9kuxISxOVo, phxSXgY8Hyw (generic EQ/mixer, console overviews), ligI6TVlwak (Kronos hardware exciter, 19 min), zjrjf6gr1dg (hi-hats), Z0FyuX7yTqA (single-plugin bass), byZFpzg5LFI (combat SFX), tzfzkTAQsnE (skipped before), uUOXzvOa7po (38 min, still later).

## Carry-overs
- W7EK9Y7io88 (10 Must-Know Tricks for Punchy Bass, 28 min): rate-limited.
- Possible later: uUOXzvOa7po, ndG-6-vONNc, TfwO3el-i1A, WZXXOkZ4-MM, kzkDoBupXKM.

## Gaps still open
- Pure phaser pads: still partial (only hit was a generic Serum FX explainer).
- Hybrid cinematic impact: largely closed (explosion/impact recipe).
- Dedicated exciter/air recipe: still open (search returned EQ/mixer generics and a hardware unit).
- Punchy bass: open-ish (carry-over W7EK9Y7io88).
