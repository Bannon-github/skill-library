# EDM pillar 8: sidechain and ducking

Goal: Duck bass, chords and pads from the kick with smooth, repeatable curves so the kick stays clear and the track gets the pumping movement of house and EDM.

**Category:** edm-core · pillar 8 of 17
**Research:** research/edm-patterns-report.md

**Theory:** Ducking gain g(t) = 1 - depth x envelope(t) after each kick; the release sets the pump. Partial wet/dry ducking leaves the element on top of the kick and raises peaks.

## Steps
1. Trigger every duck from the kick positions (in the sample lab, draw the duck curve per kick).
2. Bass/sub: deep duck (near full) lasting the kick length, recovering as the kick tail ends; release about 150-250 ms at 120-128 BPM, longer at slower tempos.
3. Chords, pads and hook: light duck of about 3-6 dB on the kick punch only, release about 50-120 ms; louder foreground parts duck a bit deeper.
4. Full-range sounds: duck only the low band so the top stays steady.
5. Pump depth by section: stronger pump in drops and French-house flavours, lighter in grooves, none in the pad intro or breakdown without kick.
6. Use smooth attack and release curves (raised cosine) so the duck itself never clicks.
7. Do not fix pumping with a 50% wet mix; reshape the curve instead, and check limiter gain reduction.

## Checks
- Kick is clearly audible through bass and chords.
- Pump is smooth with no clicks.
- Breakdown and intro are not pumped without a kick.

## Constraints
- House rule: drums enter early, about 10-12 s (by roughly the count of 8), with only the pad before them.
- House rule: melodies keep steady, fixed pitches; no pitch wobble, vibrato drift or random note choice.
- House rule: leads stay in a warm middle register (about A3-E5) or use natural sampled instruments; no shrill high synth leads.
- House rule: mixes are bright, open and energetic, never dark or muddy.
- House rule: no rapid clicking, ticking or hi-hat streams.
- House rule: lows below 120 Hz are mono; loudness about -16 to -18 LUFS (target -17); true peak at or below -1 dBTP; click scan 0.
- Grounded in research/edm-patterns-report.md (section 7, pillar 8).

Merged from 5 earlier skill ids (old ids still resolve through mcp-publish/aliases.json; full earlier text is in git history).
