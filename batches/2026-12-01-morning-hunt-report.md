# Morning synth YouTube hunt: 2026-12-01

Mode: compact library (fold-in). All 3 new skills passed `quality_check_skill.py` (clean) and `novelty_check_skill.py` (NOVEL, best overlap 0.039 / 0.047 / 0.058), folded with `pipeline/compact/fold_in.py`. LIBRARY.json 310 -> 313 (merge_log batch `2026-12-01-morning-hunt`); `mcp-publish/index.json` refreshed (33 skills), aliases updated. Transcripts: YouTube-provided captions only, pulled with direct yt-dlp (`en-orig` auto-captions), converted by `batches/work-2026-12-01/vtt2raw.py`; no ASR. Carry-over W7EK9Y7io88 fetched on the first try today.

Fetches: 9 tried, 8 transcripts, 1 rate-limited (MfVGjR8NlzE).

## Folded in (3)
| video | skill id | cluster | goal |
|---|---|---|---|
| W7EK9Y7io88 (carry-over) | punchy-bass-in-mix-filter-env-punch-hp-parallel-distortion-just-audible-kick-keyed-dynamic-eq-dip-split-top-saturate-short-reverb-in-key-ring-mod-tone | bass-design-sub-reese-808-and-layering | **Punchy bass gap.** Filter-env punch on each note; HP'd parallel distorted copy (drive 5-7 dB) raised until just audible; kick-keyed single EQ band dip at the kick fundamental (41-190 Hz -> ~79 Hz) instead of full sidechain; low/top split with saturation + <1 s reverb on top only; per-band distortion; fixed in-key ring-mod tone (E 165 Hz / 220 Hz, mix ~45%). |
| u76m19NKFmA | band-exciter-3k-band-slight-distortion-harmonics-near-8k-subtle-blend-tune-frequency-to-just-before-grit-separate-source-from-reverb | brightness-and-air-at-the-source | **Exciter/air gap.** ~3 kHz band into slight distortion -> harmonics ~8 kHz, blended barely audible; calibrate by exaggerating then back off to the point just before grit; raise the band to stop crackle on reverb-heavy sources. |
| -MGcBX0zYjc | aural-exciter-parallel-send-full-wet-blend-5-8-of-10-input-drive-sets-grunge-compressor-or-limiter-after | brightness-and-air-at-the-source | **Exciter routing.** 100%-wet send (or insert mix mode), blend 5-8/10 on melodic parts, input drive sets grunge, EQ + compressor/limiter after, send automated by section. |

Matt's preferences: ring-mod frequency is fixed per section (no wiggle automation); random "wiggle"/mud-pie resampling, vowel wobble and noise injection left out; exciter stops before crackle/clicks.

## Rejected (4), notes in distilled/<id>/REJECTED.md
- CgdRPHKa5Gw: one synth's phaser knob tour, thin, no pad recipe.
- LCIQIeVXgFc: empty-loop seamless pad; duplicate of the 11-25 seamless-loop fold.
- taFP0_k8dFg: 90s sampler pad trick; duplicate (granular cluster).
- SOiKAHWJFZA: church pad-pack session setup; product-specific, looping covered.

Skipped at triage: cvu2YhN_QJk, _6b_B90S2xU (genre walkthroughs), TpJ1EAerPN4 (generic saturation), WTsot0TTLaE (single-plugin 33 min), 9e-cma9_e88, wQ89YbTsxDY, q78tTvOl65w, TIp72YVUu3A (more exciter-plugin walkthroughs, vocal-focused), 2lNftP9Bq7k (43-min track breakdown), isochronic results (narration/listening tracks, not how-to), IXh3QdbX-DE (autopan pad; volume-gate autopan already folded 11-25), h-Kj-rlRTnE (Hindi single-plugin), b6GB-sovB-k, ROuXcSnxlUE, 2SC9N1yoJs0 (generic layering/width).

## Carry-overs
- MfVGjR8NlzE ("This ONE trick made my pads EPIC", 16 min): rate-limited.
- Possible later: uUOXzvOa7po, ndG-6-vONNc, TfwO3el-i1A, WZXXOkZ4-MM, kzkDoBupXKM.

## Gaps still open
- Pure phaser pads: still open (searches returned only module explainers).
- Dedicated exciter/air recipe: largely closed (band-exciter tuning + parallel routing).
- Punchy bass: closed (W7EK9Y7io88).
- Isochronic/brainwave how-to: no new tutorial-grade sources (only narration/listening tracks).
