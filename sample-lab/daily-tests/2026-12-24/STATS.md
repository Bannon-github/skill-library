# Daily 3-Skill Test Track — 2026-12-24: Warm Anchor

- **Date**: 2026-12-24
- **Track**: `warm-anchor-2026-12-24.mp3` (84.82 s, D minor, 88 BPM, 4/4, 30 bars + 3.0 s tail)
- **Drums enter**: Bar 4 (10.91 s) — pad-only intro before that; fixed pitch (no wobble); no hi-hats or clicking textures
- **Determinism (G4)**: Bit-identical (`cd89736a7a571647`)

## Skills Tested (all 3 previously untested, newest hunt batch)
1. **`cinematic-synth-i5beLtKguRE`** — *Classic FM House Bass / Lately Bass* (`bass-design-sub-reese-808-and-layering`)
   - **Applied**: 4-operator FM chain: Carrier (`op1`, ratio 0.5) <- Feedback Modulator (`op2`, ratio 0.5, `fb=0.95`, `sustain=0.38`) <- Mid Modulator (`op3`, ratio 1.0, phase-inverted) <- Attack Modulator (`op4`, ratio 1.0, zero-mean half-sine, +7 cents detune, phase-inverted, 60 ms decay). Velocity mapped to modulator indices (`0.50x..1.30x`).
   - **Verification**: Low velocity (`0.25`) centroid `141.3 Hz` vs high velocity (`0.95`) `296.3 Hz` (+155 Hz brightness swing); removing `op2` feedback dropped centroid from `296.3 Hz` to `241.8 Hz` (-54.5 Hz edge loss).
   - **Shortfall / note**: The skill omits exact numeric FM modulation indices and envelope ms values ("slightly sharper, shorter", "some sustain"), requiring empirical tuning; also skipped the optional slow pitch LFO per fixed-pitch preference.
2. **`cinematic-synth-HyzuC0Ym9j8`** — *'Analog Warmth' in Ableton Live?* (`brightness-and-air-at-the-source`)
   - **Applied**: Asymmetric tanh saturation (`drive=1.85`, `bias=0.26`, unity small-signal slope so fundamental is not raised) + built-in 2-pole low-pass at `9.2 kHz` + post-warmth high-shelf restore at `4.8 kHz` (`+7.8 dB` on pad, `+1.5 dB` on snare bus).
   - **Verification (100 Hz sine audit)**: Fundamental `H1 delta = -0.59 dB`; even harmonics `H2 = -17.9 dB`, `H4 = -44.2 dB` alongside odd `H3 = -36.0 dB`.
   - **Shortfall / note**: Applying saturation *after* band-passing the snare and bass initially regenerated >4 kHz transient spikes (101 click-scan hits in iter 1), requiring a post-warmth low-pass (2.65 kHz on snare, 2.4 kHz on bass mids) to reach 0 clicks.
3. **`cinematic-synth-CrYj3TMIj3Q`** — *Three-Mode Master Meter Calibration for Kick, Snare & Bass Balance* (`mix-eq-gain-staging-and-balance`)
   - **Applied**: Sequential 3-mode calibration on groove A (bars 4–12):
     - Mode 1 (Peak): Kick anchored at **-6.00 dBFS** peak.
     - Mode 2 (EBU R128 Momentary Loudness, 400 ms K-weighted): Kick read `-15.76 LUFS`; snare matched to `-15.76 LUFS`, then ear-trimmed `-1.5 dB` to `-17.26 LUFS`.
     - Mode 3 (VU Standard, 300 ms): Kick pre-gained to `-3.00 VU`; simultaneous kick+bass solved to `0.00 VU` (+3.0 VU), then ear-trimmed `-0.5 dB` (`-0.24 VU`).
   - **Shortfall / note**: Matching a short snare to a longer kick on 400 ms Momentary Loudness leaves the rhythm bus ~8–10 dB louder than a soft ambient pad, so the calibrated kick+snare+bass group needed a unified rhythm-bus trim (`0.50x`) to sit cleanly with the pad and keep stereo width in target.

## Lab Scorer Results (`TARGET.md`)
- **Score**: **100.0 / 100** (PASS) — Iterations: `[84.13, 83.29, 100.0]`
- **Loudness**: `-17.0 LUFS` | **True Peak**: `-2.57 dBTP` | **Limiter GR (M14)**: `0.0 dB`
- **Stereo & Lows**: `M3 corr = 0.52`, `M4 width = 0.56`, `M5 (<150 Hz) = -16.04 dB`, `side <120 Hz = -21.57 dB`
- **Tone & Dynamics**: `M6 tilt = -5.86 dB/oct`, `M7 balance = 3.71 dB`, `M8 harsh = 2.69 dB`, `M9 2-5k = -18.44 dB`, `M10 centroid std = 0.51 oct`, `M12 hiss = -53.34 dB`
- **Clicks**: **0**
