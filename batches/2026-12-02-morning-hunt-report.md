# Morning synth YouTube hunt: 2026-12-02

Mode: compact library (fold-in). All 6 new skills passed `quality_check_skill.py` (clean) and `novelty_check_skill.py` (NOVEL, best overlap 0.035-0.050), folded with `pipeline/compact/fold_in.py`. LIBRARY.json 313 -> 319 (merge_log batch `2026-12-02-morning-hunt`; the second skill from GiAAduRDexw got its own entry `cinematic-synth-GiAAduRDexw-2`); `mcp-publish/index.json` refreshed (33 skills), aliases updated. Transcripts: YouTube-provided captions only, pulled with direct yt-dlp (`en-orig` auto-captions), converted by `batches/work-2026-12-02/vtt2raw.py`; no ASR. Carry-over MfVGjR8NlzE fetched on the first try.

Fetches: 11 tries over 8 videos (retries spaced 75 s), 6 transcripts, 1 no captions (eiN48Hca8kM), 2 still rate-limited (VP3OmHcvMew, plus 429s on several first tries).

## Folded in (6)
| video | skill id (short) | cluster | goal |
|---|---|---|---|
| MfVGjR8NlzE (carry-over) | rising-dark-intro-pad-inverted-1-bar-lfo-... | wavetable-and-vector-morph-pads | Dark rising intro pad: 1-bar synced LFO inverted so cutoff + WT position (saw->square) RISE each bar, mirrored 2nd osc, vowel 3rd osc on a resonant filter with a looped envelope, same-pitch PM depth tied to the rise, low tube drive, big bright reverb, long-release sidechain, 169-sample delay width (mono-checked). |
| GiAAduRDexw | melodic-infused-nature-ambience-vocoder-... | vocoder-formant-and-spectral-voice-fx | Vocoder on a nature bed with a muted in-key melodic carrier (vocal swell/flute), mix ~50%; smooth beds (river/waterfall) preferred over crackling fire to avoid clicks; synth fallback. |
| GiAAduRDexw | ambient-intro-first-three-pad-frequency-picked-... | arrangement-ambient-cinematic-score | Write the intro first; custom pad from 3 frequency-picked layers (octave down / mid / octave up with delays); hold the best idea back with a low-pass in the intro; draw the energy curve (min/max, ebb and flow) before arranging. |
| vLwPvaG1_xo | trailer-percussion-role-stack-... | drum-synthesis-and-hybrid-percussion | Epic trailer percussion as role stack: close/dry low driver with lows cut + highs boosted (bass owns lows), panned woody high pair on different rhythms, big hits every other downbeat, transient+sat toppers, hard-comp ensemble, comp+dist cymbal swells tuned deeper, 12-beat risers; synth mapping. |
| YduLklXcofM | background-pad-...-ms-eq-mid-hp-600hz-side-hp-110hz-... | stereo-width-haas-midside-mono-safe | Background pad placement: sine+saw, 12 dB LP 460 Hz, 3-voice unison 20%, HP 65 / LP 4.33 kHz, then M/S EQ with mid HP ~600 Hz vs side HP ~110 Hz + side high shelf 1.35 kHz. |
| pYHFKgJSkeQ | section-switched-pad-mix-... | mix-eq-gain-staging-and-balance | Breakdown EQ keeps pad body, cloned drop EQ cuts lows, swapped by automation; gentle submix glue; reverb after comp; in the drop sidechain only the reverb (or low band) not the pad; orchestral-seating panning. |

Matt's preferences: no pitch modulation in the rising pad (looped filter envelope at a fixed rate replaces the source's free "wobbles"); "press random notes" replaced with chosen chord tones; click/clack/snap toppers with ping-pong delay left out of the drum stack; fire crackle flagged as a click risk in the vocoder bed.

## Rejected (1), note in distilled/<id>/REJECTED.md
- vhbbpuHOFzI: thin (285 words, mostly [Music]); tone-generator demo, binaural already covered.

Skipped at triage: o6rBYtj-X5U, expA_S56dFE (generic pad builds, no phaser), ogtvrwayNHM, kBQ3WxMh6pw (product/solfeggio), 5ncr8hE9yxQ (thin), I7CkQVOd00g (gliding pad, pitch glide), D2cBdtjMtgc, wC7rc_53NiM, YhM9hb77ug8, aLOYhVQbhp8 (more wavetable pads / full guide), vu2dM4iezDs, xGDrpGEfExo, spaqBr-cCFw, HErqzFpc5Es, Ww-2TtxrZTw (possible later), HznjDmQkFvA, Qz7h2974VyM, MYszni6qXNQ, uf9xNZ4eJ1w (Audacity basics / not isochronic how-to). "phaser effect on synth pad tutorial" returned nothing new.

## Carry-overs
- VP3OmHcvMew ("Industrial Cinematic drums that ROAR!", 18 min): rate-limited twice.
- Possible later: xGDrpGEfExo, spaqBr-cCFw, uUOXzvOa7po, ndG-6-vONNc, TfwO3el-i1A, WZXXOkZ4-MM, kzkDoBupXKM.

## Gaps still open
- Pure phaser pads: still open (searches return only generic pad builds / module explainers).
- Isochronic/brainwave how-to: no tutorial-grade source (only a thin tone-generator demo and caption-less videos).
- Ambient arrangement: strengthened (intro-first + hold-back + energy curve); drums: trailer role stack added.
