# Morning synth YouTube hunt: 2026-12-04

Mode: compact library (fold-in). All 3 new skills passed `quality_check_skill.py` (clean) and `novelty_check_skill.py` (NOVEL, best local overlap 0.057-0.080), folded with `pipeline/compact/fold_in.py`. LIBRARY.json 324 -> 327 (merge_log batch `2026-12-04-morning-hunt`); `mcp-publish/index.json` refreshed (33 skills), aliases updated. Transcripts: YouTube-provided captions only (direct yt-dlp, `en-orig`), converted by `batches/work-2026-12-04/vtt2raw.py`; no ASR. Carry-over XiuEzb7ze4E fetched first try.

Searches: 9 queries (2 rounds). Fetches: 10 tries over 10 videos (7 transcripts; 3 blocked by YouTube "sign in to confirm you're not a bot", 1 of those succeeded on a slower retry).

## Folded in (3)
| video | skill (short) | cluster | goal |
|---|---|---|---|
| XiuEzb7ze4E (carry-over) | binaural-chord-instrument-cents-detune-... | brainwave-binaural-isochronic-layers | Duplicate a chord instrument, detune one copy by fixed cents (~16), hard-pan L/R: beat rate scales with pitch (F3 -> ~1.6 Hz delta); cents from target rate at the root, fixed-Hz offset for alpha+; bright major-7 progression (Fmaj7/Cmaj7, Csus2, Ebmaj7, G7, Dm7). |
| 6IiC5jUKv4A | complex-wavetable-pad-unison-per-voice-...-spread-centre-voices-drop-octave-... | wavetable-and-vector-morph-pads | Evolving pad from stacked tiny differences: unison table/spectral/distortion spread, centre-drop-12 sub voices, ring mod from a silent -7 st osc, stereo-random cutoff/wavetable (L != R), river-noise swell, 32-bar synced LFO with phaser at the same rate, note-tracked EQ, dotted-1/4 smear delay. |
| CEKBMJHj-V4 | ambient-loop-de-sequencing-... | generative-ambient-drones-and-soundscapes | De-sequence a static ambient loop: layers split into faded sections at non-aligned points, frequency-shifter-feedback resampled found-sound bed, rhythmic layer dropped then re-placed note by note, wall-of-sound fader rides, wet-only octave-up send. |

Matt's preferences applied: 6IiC5jUKv4A random modulators limited to slow smooth timbre moves (never pitch), Shepard-type warp kept low; CEKBMJHj-V4 "seasick flutter" frequency-shifter automation and tape wow/flutter left out, feedback resampling low-passed (no ticks); XiuEzb7ze4E detune static. Early-drums rule added to all.

## Rejected (4), notes in distilled/<id>/REJECTED.md
- x4FSh1-EmoI: thin (669 words) cinematic drum MIDI tour; covered by trailer percussion role stack.
- 3fExmMtMMzk: comedy wub/wobble bass, LFO-to-pitch wobble; rest covered.
- xPB234u-9h0: genre talk + Eurorack gear tour; Paulstretch step already covered.
- uNz1XfVfJak: random note selection + rapid burst arps (against preferences); slow-mod ideas covered.

## Not fetched (YouTube bot check)
- rdSXzF9OHdo ("Pads From Scratch, Serum"), 8KqTkXQRnbs ("How To Create Detailed Ambiance Beds In Games & Films").

Skipped at triage: EE1CqVWq0vc (Audacity binaural, skipped 11/17), kzkDoBupXKM (still possible-later), I66_LmOTlSk, 39TxW41u_68, _ot-ZSQxgyo (skipped before), xzrPE0IYxRs (arp), OnDipGYsvEc, 6jniAuiOKnU (DnB), XKPM60RPEAo (bubbles), uqQB_kC53yo, sGgRwigo7Ag, 7qQX6YGBQEA, fXoXaWODuJs (generic Serum/Vital courses), lXCjhU-tlhE, ffsQM6_axdI, NbahluQfbpc, r5eZA50-E3s (basic loop editing), BHROTOHlTas, S8ijTLf-12s (comb/phaser leads, maybe later), uZYDDjMj1aw, sDgz1X6vBjY, Om3zB35xxTo, JyKmnHQ23NI (explainers/software), cfDG-Gw0jJ8, fKDGYAkp05Y, ByjKEl_uO9g (pop/indie), 3fExmMtMMzk-adjacent fDuGXP3HDd8, zxfbE0exXKk, 0cmUQj3A_aM, gIlpMR64KRc, YKDVc4STrr4, AMwr3PpFwMQ (generic/walkthroughs).

## Carry-overs
- rdSXzF9OHdo, 8KqTkXQRnbs (bot-check blocked).
- Possible later: xGDrpGEfExo, spaqBr-cCFw, uUOXzvOa7po, ndG-6-vONNc, TfwO3el-i1A, WZXXOkZ4-MM, kzkDoBupXKM, BHROTOHlTas.

## Gaps still open
- Pure phaser pads: still no dedicated phaser-pad build tutorial (today's Vital pad uses a phaser synced to the filter LFO, a partial).
- Isochronic production how-to: still no captioned tutorial; binaural side strengthened (cents-detune chord method); isochronic gate-rate ramp remains in-house.
- Loops: de-sequencing method added. Song structure, brightness, punchy bass, drums: nothing new today.
