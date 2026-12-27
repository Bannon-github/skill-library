# Daily 3-Skill Test Track — 2026-12-27: Phaser Pre-Rise

- **Date**: 2026-12-27
- **Track**: `phaser-pre-rise-2026-12-27.mp3` (83.0 s, D minor, 96 BPM, 4/4, 32 bars + 3.0 s tail, 1.9 MB)
- **Drums enter**: Bar 4 (10.00 s) — seamless-looped phased pad alone before that; fixed pitch (no wobble); no hats / no clicking textures; warm mid-register Rhodes melody (D4–A4)
- **Determinism (G4)**: Bit-identical (`56db8c00f87b19e2`)

## Skills Tested (all 3 previously untested; newest untested hunt skills from 2026-12-21/22/23 batches)
1. **`cinematic-synth-peChlwCphgM`** — *Phaser sound design: 1-vs-6 stages, vowel formants, pre-distortion routing, envelope dry/wet and 16th-note feedback stepper* (`pad-phaser-notch-comb-movement`)
   - **Applied**: Pad — 6 stacked stages, low-mid centre `620 Hz`, depth `±1.1 oct`, feedback `0.42`, slow rate of one cycle per `2 bars` (matched to chord changes), L/R LFO offset `90°` for spread, wet `0.55`. Bass — `4` stages pre-shaper (phaser before `1.8x` tanh), base dry/wet `0%` with a per-note decay envelope (`140 ms`, peak wet `0.70`) opening the phased signal on each attack. Reverbed pluck (`rt60 3.2 s`, `45%` wet) — `4` stages centred `700 Hz`, feedback base `0.18` plus a smoothed (`12 ms` slew) 16th-note stepper (`+0.42` depth).
   - **Result**: Audible moving notches on a test saw (spectrum dips down to `-18 dB` sweeping over time). **Fell short**: the skill gives no numeric values for feedback, depth, rate or centre Hz, so every knob was a judgement call. The 16th-note feedback stepper is a rhythmic top-end effect that sits close to Matt's "no rapid clicking textures" preference, so it was kept shallow and slewed. Vowel modes (step 2) were not used.

2. **`cinematic-synth-vvE2rZK130A`** — *Seamless ambience loop via post-render zero-crossing split, micro edge fades, half-swap, and equal-power crossfade* (`generative-ambient-drones-and-soundscapes`)
   - **Applied**: Rendered the warm pad ambience, printed its room reverb to `ambience_printed.wav` and re-read it (step 1), split at a rising zero crossing in the quietest spot near the middle away from chord changes (`10.79 s` of a `20.0 s` loop), swapped halves, overlapped the interior junction by `180 ms` with an equal-power crossfade, and verified the wrap back-to-back (wrap step `0.0167` vs 99.9th-pct step `0.115`; 50 ms level difference `0.67 dB`). Tiled 4+ times under the whole track with `30 ms` equal-power overlaps.
   - **Result**: Click-free evolving pad bed for the intro and under every section. **Fell short / adaptation**: step 3's micro edge fades (`4 ms`) to silence would dip the level at every tile join inside a continuous track, so they were applied only through the track's own start/end fades; joins use short equal-power overlaps instead. The skill is an editing technique, so it shapes the bed but adds no new timbre.

3. **`cinematic-synth-Ac7KGO6FXYU`** — *Glue 16-bar blocks: bounce the upcoming drum groove, bass or pad, place it in the break before the next block and fade it in so the next section sneaks in* (`arrangement-loop-to-song-build-drop`)
   - **Applied**: Two 2-bar breaks (bars 10–12 before Block B, bars 20–22 before Block C). In each: bounced the upcoming 2-bar drum groove (no crash), placed it ending at the block start, swept LP `380/340 Hz -> 5.2/5.6 kHz` with a level fade so it sneaks in, `+2 dB` boost; sustained fully-open bass shot of the next root faded in; duplicated pad with long decay, `100%` wet large reverb (`rt60 6 s`) and extra width (`1.35x` side), loudest point aligned to the gap end and faded in; short reverb (`0.9 s`, `22%`) softening the cut at the end.
   - **Result**: Pre-rises rise smoothly across quarters: `[-27.8, -22.5, -16.5, -10.5]` dB and `[-28.4, -22.6, -15.6, -10.7]` dB, handing into Block B (`-15.9 LUFS`) and Block C (`-15.7 LUFS`). **Fell short**: breaks sit about `-0.8`/`-2.5 LU` under the surrounding blocks, and the skill assumes 16-bar blocks, so it was scaled to 2-bar gaps in an 83 s piece. The reversed variant (step 9) was not used.

## Scores & Metrics (TARGET.md)
- **Iterations**: `88.46 (fail: M10=0.939 too much centroid swing, M6=-6.76 dark, M8=9.85)` -> `94.30 (fail: M8=11.48, 8 kHz band cliff from pad saw band-limit at 8 kHz)` -> **`100.0 (PASS)`**
- **Integrated Loudness**: `-16.9 LUFS` WAV / `-17.1 LUFS` MP3 (target `-18 .. -16 LUFS`)
- **True Peak**: `-1.90 dBTP` WAV / `-2.2 dBTP` MP3 (target `<= -1.0 dBTP`)
- **Mono Lows**: `side < 120 Hz = -27.89 dB`, `M5 (<150 Hz) = -26.33 dB`
- **Stereo & Tone**: `M3 corr = 0.61`, `M4 width = 0.49`, `M6 tilt = -5.52 dB/oct`, `M7 bal = 5.67 dB`, `M8 harsh = 3.24 dB`, `M9 2-5k = -16.69 dB`, `M10 evo = 0.76 oct`, `M12 hiss = -41.00 dB`
- **Click scan**: `0` clicks
- **Section LUFS**: `[-19.8, -16.1, -16.9, -15.9, -18.4, -15.7, -21.6]`
