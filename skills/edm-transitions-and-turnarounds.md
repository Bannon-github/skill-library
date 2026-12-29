# EDM pillar 12: transitions and turnarounds

Goal: Connect EDM sections with phrase-end turnarounds, filter builds, reversed swells, pre-drop gaps and soft impacts, without noisy risers or clicking textures.

**Category:** edm-core · pillar 12 of 17
**Research:** research/edm-patterns-report.md

**Theory:** Rising filter cutoff, rising density and short gaps signal tension; the downbeat release resolves it. Every 8-bar phrase end benefits from a small turnaround.

## Steps
1. At every 8-bar phrase end add a small turnaround: soft fill (toms, congas, brushed snare), short reversed chord swell, delay throw on the last hook note, brief gap, or one element dropping out.
2. Builds: open a low-pass on chords or pads over 4 bars and add density gradually.
3. Use reversed chord or cymbal-free swells made from the track's own sounds instead of noisy white-noise risers; keep swells smooth.
4. Pre-drop: thin or remove the low end and kick in the last bar; optional silence of one beat or one bar before the drop.
5. Drop downbeat: optional soft impact (low boom with a filtered tail) under the kick; keep it quiet and mono in the lows.
6. Into the breakdown: fade kick and bass with a gentle low-pass and let reverb tails carry over.
7. Never use rapid snare rolls, stutter clicks or ticking risers.
8. Resampled transition: record part of the track through two serial filters and a following delay. Sweep the filters in opposite directions and hold their end values while bringing in delay (feedback starts around 30) and raising delay level and feedback. Capture the result as audio, disable those effects on the original output, fade the clip in and cut its lows, then place it as a transition; if it phases against underlying parts, change its character without using pitch-wobbling chorus.

## Checks
- Each phrase boundary has a turnaround or clear change.
- No noisy or clicking risers.
- Pre-drop gap or thinning present before at least one drop.
- The recorded transition exists as a separate clip and the original track output no longer has the temporary recording effects enabled.

## Constraints
- House rule: drums enter early, about 10-12 s (by roughly the count of 8), with only the pad before them.
- House rule: melodies keep steady, fixed pitches; no pitch wobble, vibrato drift or random note choice.
- House rule: leads stay in a warm middle register (about A3-E5) or use natural sampled instruments; no shrill high synth leads.
- House rule: mixes are bright, open and energetic, never dark or muddy.
- House rule: no rapid clicking, ticking or hi-hat streams.
- House rule: lows below 120 Hz are mono; loudness about -16 to -18 LUFS (target -17); true peak at or below -1 dBTP; click scan 0.
- Grounded in research/edm-patterns-report.md (section 7, pillar 12).

Merged from 18 earlier skill ids (old ids still resolve through mcp-publish/aliases.json; full earlier text is in git history).

Added 2026-12-29: [FX Trick: Resampling Parts of Your Song (Progressive House, Resample FX)](https://www.youtube.com/watch?v=chODW5F1kR4) · `resampled-filter-delay-transition-from-own-track`.
