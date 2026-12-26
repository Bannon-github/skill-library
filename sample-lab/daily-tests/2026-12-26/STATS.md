# Daily 3-Skill Test Track — 2026-12-26: Crossfade Vault

- **Date**: 2026-12-26
- **Track**: `crossfade-vault-2026-12-26.mp3` (80.0 s, C minor, 100 BPM, 4/4, 32 bars + 3.2 s tail, 1.8 MB)
- **Drums enter**: Bar 4 (9.60 s) — cross-fed ambient looper pad alone before that; fixed pitch (no wobble); no clicking textures
- **Determinism (G4)**: Bit-identical (`ee1dfd2a7abfad4a`)

## Skills Tested (all 3 previously untested; 2 from 2026-12-24 hunt batch)
1. **`cinematic-synth-9nIAWeC5oc4`** — *Cross-fed dual-delay ambient looper with crossfader-controlled feedback and complementary FX* (`generative-ambient-drones-and-soundscapes`)
   - **Applied**: Two linked 100%-wet tempo-synced delays (`2.4 s` = 1 bar at 100 BPM) cross-fed into each other, gated live synth input (open on capture bars `[0,2], [8,10], [16,18], [22,24]`), constant-power crossfader `xf(t)` coupled to feedback (`86%` active / `34%` inactive), complementary post-delay FX (Delay 1 sweeping auto-filter LP `1.3–4.2 kHz`; Delay 2 treble-adding harmonic texture `2.2–7.6 kHz`), middle-blend breakdown (`xf=0.50` bars 18–20), and independent reverb send (`rt60=2.9 s`, `36%` wet).
   - **Result**: Strong evolving stereo bed (D1 RMS `-21.5 dB`, D2 RMS `-25.9 dB`). **Caveat found in iter 2**: Step 5's treble-adding FX after Delay 2 can self-oscillate if its makeup/side gain exceeds unity inside a ~90–95% feedback loop; capping active feedback at `0.86` and keeping Delay 2's exciter strictly in-phase and `<= 0.20` mix solved runaway build-up completely.

2. **`cinematic-synth-DFhFDrlYTng`** — *Reference-matched FM snare: fundamental, inharmonic partials, short FM transient, two noise layers, small-room verbs, bus polish & pitch decay* (`drum-synthesis-and-hybrid-percussion`)
   - **Applied**: Fixed `198 Hz` fuller-sine fundamental (`300 ms` decay, `+26 Hz / 18 ms` pitch snap, `15%` room verb) + 5 inharmonic fixed-Hz FM partials (`295, 451, 722, 1340, 2090 Hz`, alternating levels `80/60/80/60/50`, unlinked decays `270->95 ms`, light cross-FM `0.14` & feedback `0.10`, `22%` darker room verb) + short high-ratio FM transient (`1150 Hz`, ratio `3.73`, `15 ms` decay) + band-pass noise body (`750–2400 Hz`, `110 ms`) + high-pass snare buzz (`2.1–3.9 kHz`, `160 ms`, `18%` room verb) + bus overdrive, 3.5:1 compression, EQ (HP `100 Hz`, `+2.5 dB @ 198 Hz`, gentle shelf), and `15%` studio room verb.
   - **Result**: Punchy, organic backbeat snare (`-4.6 dB` peak). **Caveat found in iter 1**: Step 7's unconstrained high-pass snare buzz created 80 >4 kHz transient spikes against a dark bed; capping buzz/bus LP around `3.6–3.9 kHz` with a `12 ms` buzz onset ramp eliminated all clicks (`0`) while keeping crisp snap.

3. **`cinematic-synth-nDBXNe8JKgI`** — *Turn any sound into a riser with one reverb: freeze with overdub (cut off) so it builds, then automate reverb size from high to low* (`risers-impacts-transition-fx`)
   - **Applied**: Plain wide 4-tap stereo algorithmic reverb (input filter/ER/diffusion/chorus off, minimum pre-delay) fed by the live track's looper pad + FM snare hit during Build 1 (bars 10–12) and Build 2 (bars 20–22), Freeze Cut OFF (`overdubFeedback=0.94`), smooth fractional-delay Size sweep from `1.0 -> 0.38` / `0.34` to re-pitch upward without crackles, 100% wet with post-reverb filter sweep `850 Hz -> 7.8 kHz`.
   - **Result**: Clean, rising transition swells (RMS `-19.9 dB` and `-18.6 dB`) that lift Build 1 (`-15.9 LUFS`) and Build 2 (`-17.0 LUFS`) naturally into Chorus 1 and Climax. **Caveat**: Step 4's overdub build starts quiet (`-36 dB` in iter 1) and needs generous input feed + output makeup gain so the rising tail sits at mix level.

## Scores & Metrics (TARGET.md)
- **Iterations**: `94.49 (fail: M6=-8.18, 80 clicks)` -> `62.43 (fail: D2 side feedback runaway)` -> **`100.0 (PASS)`**
- **Integrated Loudness**: `-16.8 LUFS` (target `-18 .. -16 LUFS`)
- **True Peak**: `-1.46 dBTP` (target `<= -1.0 dBTP`)
- **Mono Lows**: `side < 120 Hz = -30.69 dB`, `M5 (<150 Hz) = -23.57 dB`
- **Stereo & Tone**: `M3 corr = 0.67`, `M4 width = 0.45`, `M6 tilt = -4.96 dB/oct`, `M7 bal = 4.18 dB`, `M8 harsh = 3.03 dB`, `M9 2-5k = -12.69 dB`, `M10 evo = 0.81 oct`, `M12 hiss = -70.34 dB`
- **Click scan**: `0` clicks
- **Section LUFS**: `[-18.3, -16.4, -15.9, -16.0, -18.3, -17.0, -15.5, -20.8]`
