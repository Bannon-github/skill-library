# EDM pillar 11: synthesis colour

Goal: Add synth colour (filtered plucks, FM keys and bells, gentle modulation) to EDM tracks while routing all modulation to timbre, filter or level, never to the pitch of melodic parts.

**Category:** edm-core · pillar 11 of 17
**Research:** research/edm-patterns-report.md

**Theory:** Subtractive filters remove harmonics (low-pass warms, high-pass thins); FM sidebands at fc +/- k fm give keys, bells and plucks; decaying FM index gives a bright attack and mellow tail.

## Steps
1. Plucks and stabs: saw or square into a low-pass with a fast attack and 100-400 ms decay, low sustain; key-tracking 50-100% keeps higher notes bright.
2. FM colour: ratio 1:1 or 2:1 for keys, 3.5:1 for bells; index high at the attack and decaying over 0.2-2 s; keep bells soft and in the middle register.
3. Filter choice: low-pass for warmth, band-pass for focused stabs, high-pass to thin; resonance low to moderate (Q about 0.7-3) to avoid whistles.
4. Movement: slow LFOs (bars-long) or envelopes on cutoff, wavetable position, pan or level.
5. Pitch modulation only as static detune for width; no vibrato, random pitch or pitch LFOs on hooks or chords.
6. Keep synth colour parts below the hook in level and out of the shrill high register; low-pass harsh tops.
7. Arpeggios: soft plucked or harp-like patterns in the middle register, panned gently, never rapid clicking.

## Checks
- No pitch modulation on melodic parts.
- Synth colour stays warm and below the hook.
- No harsh resonant peaks.

## Constraints
- House rule: drums enter early, about 10-12 s (by roughly the count of 8), with only the pad before them.
- House rule: melodies keep steady, fixed pitches; no pitch wobble, vibrato drift or random note choice.
- House rule: leads stay in a warm middle register (about A3-E5) or use natural sampled instruments; no shrill high synth leads.
- House rule: mixes are bright, open and energetic, never dark or muddy.
- House rule: no rapid clicking, ticking or hi-hat streams.
- House rule: lows below 120 Hz are mono; loudness about -16 to -18 LUFS (target -17); true peak at or below -1 dBTP; click scan 0.
- Grounded in research/edm-patterns-report.md (section 7, pillar 11).

Merged from 46 earlier skill ids (old ids still resolve through mcp-publish/aliases.json; full earlier text is in git history).
