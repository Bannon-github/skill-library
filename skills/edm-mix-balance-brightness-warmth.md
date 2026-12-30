# EDM pillar 15: mix balance, brightness and warmth

Goal: Balance an EDM mix so it is bright, open and warm: gain staging, EQ by frequency role, low-mid mud control, gentle saturation, and brightness from sources and a gentle high shelf.

**Category:** edm-core · pillar 15 of 17
**Research:** research/edm-patterns-report.md

**Theory:** Bass share (60-250 Hz) is similar across genres, while energy above 4 kHz runs from about 11% in ambient to about 37% in dance/EDM and house; a bright top end defines EDM. Excess 250-500 Hz causes mud.

## Steps
1. Gain stage stems with headroom; balance with levels first: kick and bass, then hook, then chords, pads and FX.
2. Frequency roles: sub 20-60 Hz, bass 60-250 Hz, low-mids 250-500 Hz (warmth, mud if excess), mids 500 Hz-2 kHz (hook clarity), upper mids 2-6 kHz (attack), highs 6-16 kHz (brightness).
3. High-pass non-bass parts (pads and chords about 150-250 Hz); cut mud around 200-400 Hz rather than boosting everything.
4. Leave the hook's register clear: chords sit around it, not on top of it.
5. Warmth from sampled instruments and gentle saturation on the bass mid-layer, chords and drum bus; keep the sub clean.
6. Brightness at the source: open filters, string sheen, airy pads, bright reverb tails; optional quiet air above 8 kHz; finish with a gentle 10-12 kHz shelf of +1-3 dB if needed.
7. Avoid harshness: soften sharp attacks, keep leads mid-register, check 2-5 kHz.
8. Check spectral tilt and centroid against earlier bright renders; fix darkness by opening filters or adding air, not by raising loudness.
9. Hook-triggered dynamic EQ: if a pad still masks the hook, put a dynamic EQ on the pad and feed the hook to its external detector (control only). Overlay both spectra, place a light cutting band on the overlap (for example near the hook fundamental), and tune threshold, ratio, attack and release; add bands for other clashes. Mute the hook to verify the pad recovers its full spectrum; then the cut should return with the hook.
10. Loudness-matched reference overlay: route a reference track directly to monitoring, bypassing the mastering chain, and put matching gain, LUFS meters and spectrum analyzers on it and the master. Measure integrated LUFS for the loudest part of each, resetting between measurements, and lower the reference with utility gain by the difference. Feed the post-gain reference only to a second analyzer input, overlay and freeze both spectra, then solo and adjust the mix elements in any mismatched range. Repeat for matching sections such as breakdowns, using per-section gain automation or removing bass; never include the reference audio in the track.

## Checks
- Mix sounds bright and open, not dark or muddy.
- Low-mid build-up controlled.
- Hook clearly audible above the beds.
- When the hook is silent, the background pad retains its full spectrum and the dynamic EQ shows no cut.
- Reference comparisons use loudness-matched audio and corresponding song sections.

## Constraints
- House rule: drums enter early, about 10-12 s (by roughly the count of 8), with only the pad before them.
- House rule: melodies keep steady, fixed pitches; no pitch wobble, vibrato drift or random note choice.
- House rule: leads stay in a warm middle register (about A3-E5) or use natural sampled instruments; no shrill high synth leads.
- House rule: mixes are bright, open and energetic, never dark or muddy.
- House rule: no rapid clicking, ticking or hi-hat streams.
- House rule: lows below 120 Hz are mono; loudness about -16 to -18 LUFS (target -17); true peak at or below -1 dBTP; click scan 0.
- Grounded in research/edm-patterns-report.md (section 7, pillar 15).

Merged from 26 earlier skill ids (old ids still resolve through mcp-publish/aliases.json; full earlier text is in git history).

Added 2026-12-29: [Eliminate Frequency Masking - Free and Simple Mixing Technique](https://www.youtube.com/watch?v=ONBw9mlWfF0) · `hook-triggered-dynamic-eq-unmasking`.

Added 2026-12-30: [How to Actually Mix with References (and free tools!)](https://www.youtube.com/watch?v=eh5glnKEjoo) · `loudness-matched-reference-spectrum-overlay`.
