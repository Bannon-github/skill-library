# EDM pillar 9: chord beds and pads

Goal: Build warm, wide EDM chord beds and pads from sampled Rhodes/strings plus a softly filtered supersaw bed with static detune, adding movement through filters rather than pitch.

**Category:** edm-core · pillar 9 of 17
**Research:** research/edm-patterns-report.md

**Theory:** Detuned voices beat at the difference of their frequencies; 5-9 voices at 10-25 cents give a chorus-like shimmer. Static detune widens without wobbling pitch. Filter and wavetable motion change timbre, not pitch.

## Steps
1. Layer a sampled chord instrument (Rhodes, strings, or piano) with a supersaw bed.
2. Supersaw: 5-9 voices (odd count keeps a centre voice), static detune 10-25 cents (up to about 50 only for a trance supersaw), spread across stereo but keep lows mono.
3. Filter: 12/24 dB low-pass, cutoff about 1.5-4 kHz but not so low that the bed turns dark; slow LFO or automation on cutoff (0.05-0.3 Hz or per phrase) for movement.
4. Amp envelope: attack 0.3-1.5 s for pads, release 1-3 s; chord stabs use short decay with smooth 3-5 ms edges.
5. Chord stabs in drops: rhythmic, sidechained stabs of the voiced chords; French-house flavour opens a low-pass on the chord loop over phrases.
6. Optional notch movement: slow phaser (4-8 stages, 1-2 bar cycle, shallow depth) on pads; check mono.
7. High-pass beds at 150-250 Hz; duck lightly to the kick; check mono and reduce width if the bed thins.
8. Never modulate pitch on beds or chords; no random pitch offsets.

## Checks
- Detune is static; no audible pitch wobble.
- Bed is warm but bright enough, not dark.
- Width collapses cleanly in mono.

## Constraints
- House rule: drums enter early, about 10-12 s (by roughly the count of 8), with only the pad before them.
- House rule: melodies keep steady, fixed pitches; no pitch wobble, vibrato drift or random note choice.
- House rule: leads stay in a warm middle register (about A3-E5) or use natural sampled instruments; no shrill high synth leads.
- House rule: mixes are bright, open and energetic, never dark or muddy.
- House rule: no rapid clicking, ticking or hi-hat streams.
- House rule: lows below 120 Hz are mono; loudness about -16 to -18 LUFS (target -17); true peak at or below -1 dBTP; click scan 0.
- Grounded in research/edm-patterns-report.md (section 7, pillar 9).

Merged from 56 earlier skill ids (old ids still resolve through mcp-publish/aliases.json; full earlier text is in git history).
