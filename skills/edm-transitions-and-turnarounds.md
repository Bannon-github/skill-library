# EDM pillar 12: transitions and turnarounds

Goal: Connect EDM sections with phrase-end turnarounds, filter builds, reversed swells, pre-drop gaps and soft impacts, without noisy risers or clicking textures.

**Category:** edm-core · pillar 12 of 17
**Research:** research/edm-patterns-report.md

**Theory:** Rising filter cutoff, rising density and short gaps signal tension; the downbeat release resolves it. Every 8-bar phrase end benefits from a small turnaround.

## Steps
1. At every 8-bar phrase end choose one small turnaround for the last beat or last bar: a soft tom, conga or brushed-snare fill, a reversed chord swell, a delay throw on the last hook note, a brief gap, or one element dropping out. Alternate between these choices across phrases.
2. First drum entry: keep the opening about 10-12 s as pad only. If a transition is needed, use a smooth tonal swell from the same chord and bring the full first drum hit in on the downbeat; do not start fills before that entry.
3. Builds: over 4 bars, open a low-pass on chords or pads from about 1.5 kHz toward 4 kHz and add layers or sustained density gradually. Add density with held or eighth-note parts, never rapid snare rolls, stutter clicks or ticking risers.
4. Reversed swells: take a chord from the track, bounce a fully wet reverb, reverse it, and trim it to 1 bar (up to 2 bars for a major drop). Fade in its start, high-pass the swell around 150-250 Hz, and align its peak with the next downbeat, ending it with a 3-5 ms fade. Prefer these to noisy white-noise risers.
5. Pre-drop: remove the kick and reduce or remove the sub and bass in the last bar. Optionally leave a final gap of one beat (or one bar for a more dramatic stop), fading its edges by 3-5 ms. On the drop downbeat, restore kick, sub, bass and hook together and end or lower the transition so it does not mask them.
6. Drop impact: optional soft, low boom with a filtered tail, quieter than the kick and mono below 120 Hz. Check the sum with the kick in mono and remove the boom if the low end loses punch.
7. Into the breakdown: stop or fade out kick and bass at the boundary and let the existing reverb tails carry across for about 1-2 bars, then settle into the breakdown's sustained parts.
8. Resampled transition: record part of the track through two serial filters followed by a delay. Sweep the filters in opposite directions and hold their end values while bringing in delay (feedback starts around 30) and raising delay level and feedback. Capture the result as audio, disable those effects on the original output, fade the clip in and cut its lows, then place it as a transition; if it phases against underlying parts, change its character without using pitch-wobbling chorus.

## Checks
- Each phrase boundary has a turnaround or clear change.
- No noisy or clicking risers.
- Pre-drop gap or thinning present before at least one drop.
- The recorded transition exists as a separate clip and the original track output no longer has the temporary recording effects enabled.
- Reversed swells peak on the intended downbeat and stop without masking the drop.
- The intro remains pad-only before the first drum entry.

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

Revised 2026-12-31 using research/edm-patterns-report.md (sections 3.1, 3.2, 3.6, 3.7, 4.5). Additional timing and level ranges are starting defaults; adjust them by listening.
