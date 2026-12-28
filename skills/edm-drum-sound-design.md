# EDM pillar 6: drum sound design

Goal: Make or choose drum sounds that are punchy but soft-edged: a kick tuned to the key, a warm snare or clap, soft percussion, with transients softened so nothing triggers clicks.

**Category:** edm-core · pillar 6 of 17
**Research:** research/edm-patterns-report.md

**Theory:** Kick = sine with a fast pitch drop (transient, body, tail). Snare = tuned body plus noise. Clap = a few noise bursts plus a tail. A sweep that is too short sounds like a click; a decay that leaves silence before the next kick gives the bass room.

## Steps
1. Kick: sine body with pitch envelope from about 150 Hz down to 45-55 Hz in about 35 ms; amp decay 200-400 ms, shortened so the tail ends before the next kick or bass note.
2. Tune the kick body near the key's root or fifth where possible.
3. Soften the kick transient: fade in the attack over 2-5 ms, low-pass the click, high-pass at about 20 Hz; avoid a dark, boxy body (narrow dip near 80 Hz if needed).
4. Snare/clap: two tuned body tones (about 180/330 Hz) plus band-passed noise about 1.5-6 kHz, decay 60-150 ms; clap as three noise bursts about 10 ms apart. Keep the top soft, not fizzy.
5. Percussion: congas, toms, rim and brushed snare from sampled GM kits or soft synthesis; band-limit bright tops.
6. Layering: combine a sampled hit with a synth body only if it adds punch; check phase alignment and sum in mono.
7. Drum bus: gentle saturation, optional light low-pass to soften edges; short fades on every hit start and end.

## Checks
- Kick attack is not clicky; click scan shows no drum-related clicks.
- Kick tuned near the key.
- Percussion tops are soft, no hissy hats.

## Constraints
- House rule: drums enter early, about 10-12 s (by roughly the count of 8), with only the pad before them.
- House rule: melodies keep steady, fixed pitches; no pitch wobble, vibrato drift or random note choice.
- House rule: leads stay in a warm middle register (about A3-E5) or use natural sampled instruments; no shrill high synth leads.
- House rule: mixes are bright, open and energetic, never dark or muddy.
- House rule: no rapid clicking, ticking or hi-hat streams.
- House rule: lows below 120 Hz are mono; loudness about -16 to -18 LUFS (target -17); true peak at or below -1 dBTP; click scan 0.
- Grounded in research/edm-patterns-report.md (section 7, pillar 6).

Merged from 29 earlier skill ids (old ids still resolve through mcp-publish/aliases.json; full earlier text is in git history).
