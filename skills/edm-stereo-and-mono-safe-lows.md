# EDM pillar 14: stereo image and mono-safe lows

Goal: Make an EDM mix wide in the mids and highs while keeping sub, kick and bass fundamentals mono and centred below about 120 Hz, and check mono compatibility.

**Category:** edm-core · pillar 14 of 17
**Research:** research/edm-patterns-report.md

**Theory:** Width comes from left/right differences (detune, panning, stereo reverb). Correlation near +1 is mono, near 0 wide, negative risks cancellation. Haas delays widen but comb-filter in mono.

## Steps
1. Centre and mono: kick, sub and bass fundamentals; sum everything below 120 Hz to mono (side high-pass at about 120 Hz).
2. Width sources: statically detuned supersaws, stereo sampled strings, gently panned arpeggios, stereo reverb and ping-pong delay.
3. Prefer decorrelation (detune, different filter cutoffs, chord notes split left/right) over Haas delays.
4. Keep the hook and lead centred or only slightly wide so they stay solid.
5. Check: side energy below 120 Hz strongly negative (past renders about -30 dB relative); correlation not negative; mono fold-down loses no important part.

## Checks
- side_lt120_db strongly negative (about -25 dB or lower).
- Mono fold-down keeps kick, bass and hook.
- No negative correlation.

## Constraints
- House rule: drums enter early, about 10-12 s (by roughly the count of 8), with only the pad before them.
- House rule: melodies keep steady, fixed pitches; no pitch wobble, vibrato drift or random note choice.
- House rule: leads stay in a warm middle register (about A3-E5) or use natural sampled instruments; no shrill high synth leads.
- House rule: mixes are bright, open and energetic, never dark or muddy.
- House rule: no rapid clicking, ticking or hi-hat streams.
- House rule: lows below 120 Hz are mono; loudness about -16 to -18 LUFS (target -17); true peak at or below -1 dBTP; click scan 0.
- Grounded in research/edm-patterns-report.md (section 7, pillar 14).

Merged from 15 earlier skill ids (old ids still resolve through mcp-publish/aliases.json; full earlier text is in git history).
