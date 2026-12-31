# EDM pillar 8: sidechain and ducking

Goal: Duck bass, chords and pads from the kick with smooth, repeatable curves so the kick stays clear and the track gets the pumping movement of house and EDM.

**Category:** edm-core · pillar 8 of 17
**Research:** research/edm-patterns-report.md

**Theory:** Ducking gain g(t) = 1 - depth x envelope(t) after each kick; the release sets the pump. Partial wet/dry ducking leaves the element on top of the kick and raises peaks.

## Steps
1. Build one duck-trigger list from the actual kick events, including fills, and use it for every ducked part (in the sample lab, draw the duck curve per kick). Changing or removing a kick must update its duck as well.
2. Bass/sub: start the deep duck on the kick attack and hold it near full depth through the kick body, then release over 150-250 ms at 120-128 BPM (longer at slower tempos). End the release before the next kick: one beat is 500 ms at 120 BPM and about 469 ms at 128 BPM.
3. Chords, pads and hook: duck 6 dB on drops and 3 dB in lighter grooves, only around the kick punch, with a 50-120 ms release. A foreground hook may use the deeper end if it still masks the kick.
4. To convert a reduction in dB into the gain curve, set depth = 1 - 10^(-reduction_dB/20): 3 dB is about 0.29, 6 dB is about 0.50, and 20 dB is 0.90. Use gain reduction on the full layer rather than a partial wet/dry mix.
5. Full-range sounds: split at 120 Hz and duck the low band deeply like the bass, leaving the upper band steady or giving it only the light 3-6 dB duck. Recombine the bands in mono and stereo to check that the split does not thin the sound.
6. Set depth by section: strongest in drops and French-house flavours, lighter in grooves. Disable ducking in the pad-only intro and in any breakdown without a kick; restore it on the first returning kick, including the early drum entry around 10-12 s.
7. Use raised-cosine attack and release curves; start with a 2-5 ms attack to avoid clicks. If the kick still masks the bass, shorten or move the bass note and reshape the duck (research/edm-patterns-report.md, sections 4.2 and 4.5) before adding limiting.
8. If the result pumps too much or raises peaks, reshape the curve depth and release instead of using a 50% wet mix. Compare limiter gain reduction before and after the change.

## Checks
- Kick is clearly audible through bass and chords.
- Pump is smooth with no clicks.
- Breakdown and intro are not pumped without a kick.
- Every duck aligns with an actual kick and recovers before the next kick.
- Bass ducks are deeper than chord, pad and hook ducks.

## Constraints
- House rule: drums enter early, about 10-12 s (by roughly the count of 8), with only the pad before them.
- House rule: melodies keep steady, fixed pitches; no pitch wobble, vibrato drift or random note choice.
- House rule: leads stay in a warm middle register (about A3-E5) or use natural sampled instruments; no shrill high synth leads.
- House rule: mixes are bright, open and energetic, never dark or muddy.
- House rule: no rapid clicking, ticking or hi-hat streams.
- House rule: lows below 120 Hz are mono; loudness about -16 to -18 LUFS (target -17); true peak at or below -1 dBTP; click scan 0.
- Grounded in research/edm-patterns-report.md (section 7, pillar 8).

Merged from 5 earlier skill ids (old ids still resolve through mcp-publish/aliases.json; full earlier text is in git history).

Revised 2026-12-31 using research/edm-patterns-report.md (sections 4.2, 4.5). Additional timing and level ranges are starting defaults; adjust them by listening.
