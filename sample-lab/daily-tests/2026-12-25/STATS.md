# Daily 3-Skill Test Track — 2026-12-25: Comb Cathedral

- **Date**: 2026-12-25
- **Track**: `comb-cathedral-2026-12-25.mp3` (83.0 s, D minor, 90 BPM, 4/4, 30 bars + 3.0 s tail, 2.0 MB)
- **Drums enter**: Bar 4 (10.67 s) — dual-comb pad-only intro before that; fixed pitch (no wobble); no clicking textures
- **Determinism (G4)**: Bit-identical (`08a536fbe1dd4a0a`)

## Skills Tested (all 3 previously untested, from today's 2026-12-25 morning hunt batch)
1. **`cinematic-synth-CPlLPFNRFJk`** — *Dual Series Comb-Filter Pad with Safety Compressor, Vocal Layer, Chorus & Post-FX Macro Filter* (`pad-phaser-notch-comb-movement`)
   - **Applied**: 3-oscillator analog pad (osc2 square 1 octave down, 4-voice stereo unison detune `[-15, -5, +5, +15]` cents, 1.0 s attack, 0.72 sustain, 3.0 s decay/release) + soft vocal formant texture layer -> pre-EQ (HPF 165 Hz + low-mid mud cut) -> dual series comb filters (Filter 1 smooth feedback comb sweeping `261.6 Hz -> 6.4 kHz`, `fb=0.44`; Filter 2 feedforward comb at `261.6 Hz`, `ff=0.42`) -> **8:1 safety compressor** -> stereo chorus (`28%` wet) -> post-FX resonant LP macro filter (`2.6–8.8 kHz`, `Q=0.95`, modulated by Macro 1 + slow convex Env 2) placed strictly before high-passed stereo delay (`34%` wet, HPF `280 Hz`) and ducked shimmer reverb (`47%` wet).
   - **Verification**: Pre-safety peak `-3.65 dBFS`; 8:1 safety compressor actively tamed comb peaks by `2.71 dB`.
   - **Shortfall / note**: The skill omits exact comb feedback percentage and post-FX macro cutoff Hz floor/ceiling; setting the macro LP floor too low (`950 Hz` in iter 1) pushed track tilt to `-10.41 dB/oct` (too dark), while raising the floor to `2.6 kHz` opened the comb shimmer cleanly.
2. **`cinematic-synth-pJ_mM8s3Cyo`** — *Multiband High-Band Dynamic Air Enhancer, Parallel Blend & Sidechain Filter Shaping* (`brightness-and-air-at-the-source`)
   - **Applied**: Zero-phase high-band-only upward enhancer (`>4.6 kHz`) with stereo-linked HPF+tilt sidechain detector (`4.8 kHz` HPF, `+4.5 dB` tilt), fixed `4:1` upward ratio, `95%` drive, and conservative `12%` parallel wet blend on the pad + orchestra + choir bus (lows `<300 Hz` strictly bypassed). Also applied the inverse downward-expansion mode (`>3.6 kHz`, `1.8:1`, `35%` wet) on the bright piano + pluck + arp bus to smooth spiky transients.
   - **Verification**: Low band `<300 Hz` delta `-90.26 dB` (untouched); high band `>4.6 kHz` lifted `+4.65 dB` (mean upward boost `17.7 dB` inside parallel path); downward-expand bus smoothed highs by `-0.57 dB`.
   - **Shortfall / note**: The skill doesn't specify the high-band crossover frequency — splitting at `3.2 kHz` in iter 2 lifted the 2–5 kHz harsh band (`M9 = -9.68 dB`), whereas moving the split to `4.6 kHz` kept `M9 = -13.07 dB` (silky air without presence fatigue). Also requires zero-phase (linear-phase) band splitting so parallel blending doesn't phase-cancel.
3. **`cinematic-synth-sAdmSxajm-I`** — *Cinematic Hybrid Arrangement: Shimmer Piano, Split-Voice Orchestra, Breathing Choir & Solo Cello Breakdown* (`arrangement-ambient-cinematic-score`)
   - **Applied**: Full 30-bar arc over the skill's `Dm9 -> Cadd9 -> Am7 -> Bbmaj7` progression: pad-only intro (bars 0–4) -> groove A with shimmer piano (steady lyrical D4–A4 melody), ping-pong delayed pluck doubling, pulsing analog bass, deep cinematic hits at `10.67 s`, and low-expression strings/horns (bars 4–12) -> chorus 1 with hybrid braam swell, split-voice strings/brass expression ramp, driving violin ostinato, breathing choir (`1.5` bars on / `0.5` bar breath pause), and warm mid-register arp ear candy (bars 12–18) -> heavily compressed (`6:1`, `12.38 dB` GR) cavernous-reverbed (`3.2 s` RT60) solo cello breakdown over soft choir (bars 18–22) -> climax (bars 22–26) -> mirrored reverse-intro outro (bars 26–30).
   - **Verification**: Section LUFS arc `[-22.3, -17.3, -14.7, -20.2, -14.4, -20.0]` shows clear intro bloom, chorus lift, intimate breakdown drop (`-5.5 LU`), climax peak, and reverse outro.
   - **Shortfall / note**: Works cleanly as written; to honor the early-drums rule (~12 s, pad-only before), the shimmer piano entered with the pulsing bass and deep hits at bar 4 (`10.67 s`) rather than solo before bar 4.

## Lab Scorer Results (`TARGET.md`)
- **Score**: **100.0 / 100** (PASS) — Iterations: `[92.77, 97.47, 100.0]`
- **Loudness**: `-17.0 LUFS` | **True Peak**: `-1.47 dBTP` | **Limiter GR (M14)**: `1.29 dB`
- **Stereo & Lows**: `M3 corr = 0.64`, `M4 width = 0.46`, `M5 (<150 Hz) = -20.07 dB`, `side <120 Hz = -26.23 dB`
- **Tone & Dynamics**: `M6 tilt = -4.48 dB/oct`, `M7 balance = 5.08 dB`, `M8 harsh = 2.45 dB`, `M9 2-5k = -13.07 dB`, `M10 centroid std = 0.67 oct`, `M12 hiss = -53.86 dB`
- **Clicks**: **0**
