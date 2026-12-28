# Daily 3-Skill Test Track — 2026-12-28: Animated Loop Blueprint

- **Date**: 2026-12-28
- **Track**: `animated-loop-blueprint-2026-12-28.mp3` (88.33 s, A minor, 90 BPM, 4/4, 32 bars + 3.0 s tail, 2.8 MB)
- **Drums enter**: Bar 4 (10.67 s) — animated wavetable pad loop + dark soundscape alone before that; fixed pitch (no wobble); no hats / no clicking textures; warm mid-register soft lead (A3–F4)
- **Determinism (G4)**: Bit-identical (`710af26c98d08fc6`)

## Skills Tested (all 3 previously untested; all from the newest hunt batch 2026-12-28-batch-01)
1. **`cinematic-synth-C9XS3gjkhVU`** — *Animate a wavetable pad: non-retriggering synced LFO on both wavetable positions with LFO attack, inverted LFO on oscillator pans, HP envelope slope, fading-in noise unison* (`wavetable-and-vector-morph-pads`)
   - **Applied**: 4-frame additive wavetable (warm sine/triangle -> rounded saw -> brighter saw), both oscillators driven by one tempo-synced 4-bar LFO with retrigger off (phase from absolute time), position depth `0.32` around centre `0.45`, LFO attack `6 s` so movement swells in over each held chord; oscillators panned `-/+0.55` with the same LFO inverted on pan (`±0.35`); 12 dB HP whose cutoff starts at `520 Hz` and slopes down over `~1.5 s` to set cutoff `170 Hz`, with a `1.2 s` release sweeping back up; band-passed (`2.5–7.5 kHz`) noise-unison air at level `0.06`, fading in over `4 s`.
   - **Result**: Slowly evolving stereo pad that is the whole intro and the bed under every section. **Fell short / unclear**: the skill gives no numbers for LFO rate, depth, pan depth or noise level, and the "~412 Hz as too far" sustain note is ambiguous (read as: don't let the HP resting cutoff sit too high, so resting HP kept at 170 Hz).

2. **`cinematic-synth-UwkOSag2-z0`** — *Bar-length pad/atmosphere loop: stable section, stretch to 2/4/8 bars, overlap the restored start over the end, consolidate seam check, non-repeating modulation* (`generative-ambient-drones-and-soundscapes`)
   - **Applied**: Rendered the animated pad with its attack (`pad_source.wav`), kept the 2-bar attack aside, took the stable middle rendered `4.4%` long and resampled it to exactly 8 bars + `400 ms` overlap, cut the start at a rising zero crossing, trimmed `400 ms`, restored that beginning overlapping the end with an equal-power crossfade, wrote the consolidated loop (`pad_loop_consolidated.wav`) and checked the wrap (wrap step `0.0076` vs 99.9th-pct step `0.083`; 50 ms level difference `1.49 dB`). Original attack placed in front with a long fade into the loop body. De-looping: unsynced chorus (`0.37 Hz`, `28%` wet), noise texture (`1.8–6 kHz`) moved by a slow `0.071 Hz` LFO, dotted-eighth ping-pong delay (`14%`), reverb (`3.0 s`, `26%`), gentle 2:1 compression (max `2.7 dB` GR), `-1.5 dB` dip at `250 Hz`.
   - **Result**: Seamless 8-bar pad loop tiled across the track, click-free. **Fell short**: the skill wants the start going up and the end going down; after the crossfade both edges slope down (`-0.016`, `-0.020`), though the wrap step is far below typical steps. The skill gives no overlap length, so `400 ms` was chosen.

3. **`cinematic-synth-uUOXzvOa7po`** — *Ambient track blueprint: brief, dummy-clip role map, short bass idea stretched into slow time, minute-by-minute arc, shared reverb glue* (`arrangement-ambient-cinematic-score`)
   - **Applied**: Brief and dummy role map stored in `recipe.json` (soundscape, pad, bass, drums, sequence, lead, ear candy). Arc scaled from ~7 min to 32 bars: atmosphere 0–4 | bass enters 4–10 | sparse lead + sequence 10–18 | peak 18–24 | exit 24–32 (lead gone from bar 24, sequence returns softly bars 27–31, bass/atmosphere remain). Soundscape: long 4-bar notes, LP `420 Hz`. Bass: roots held 2 bars each (stretched slow time), 2 voices `±6 cents`, 24 dB LP `520 Hz`, free-running 8-bar LFO on cutoff (`±0.35 oct`), `0.6 s` attack / `1.8 s` release. Sequence: eighth notes with 4-bar LFO. Lead: sparse off-grid phrases. Ear candy: 4 slow notes, all `<= B4`. Same shared reverb (`3.4 s`) on every layer.
   - **Result**: Clear arc, section LUFS `[-19.4, -17.7, -15.8, -15.3, -18.1]`. **Fell short / adaptation**: the blueprint is a beatless 5–7 minute ambient piece; drums were added from bar 4 for Matt's taste, and the minute arc was compressed to ~88 s. Source soundscape LP ~215 Hz was raised to 420 Hz to keep body.

## Scores & Metrics (TARGET.md)
- **Iterations**: `98.72 (pass, M5=-13.7 side lows, 3 click-scan hits from slow dark fade-in)` -> `99.94` -> `99.94` -> `99.60` -> `99.83` -> `99.94 (clicks 0, M13 start dropout)` -> **`100.0 (PASS)`**
- **Integrated Loudness**: `-16.9 LUFS` WAV / `-16.9 LUFS` MP3 (target `-18 .. -16 LUFS`)
- **True Peak**: `-2.91 dBTP` WAV / `-2.9 dBTP` MP3 (target `<= -1.0 dBTP`)
- **Mono Lows**: `side < 120 Hz = -23.7 dB` (FFT check `-30.4 dB`), `M5 (<150 Hz) = -18.71 dB`
- **Stereo & Tone**: `M3 corr = 0.60`, `M4 width = 0.50`, `M6 tilt = -6.27 dB/oct`, `M7 bal = 5.46 dB`, `M8 harsh = 1.63 dB`, `M9 2-5k = -17.43 dB`, `M10 evo = 0.60 oct`, `M12 hiss = -45.69 dB`
- **Click scan**: `0` clicks
- **Section LUFS**: `[-19.4, -17.7, -15.8, -15.3, -18.1]`

## Iteration notes
- Side high-pass raised from 120 Hz to 160 Hz to centre the 120–150 Hz side (M5).
- A bug in the attack/loop crossfade (fade-out overwrote the fade-in) caused a level jump at 1.33 s; fixed.
- Slow intro fade plus dark soundscape made the >4 kHz click scan fire on inaudible (~-90 dB) rising highs and left the first frame below -60 dBFS (M13); shortened the start fades.
