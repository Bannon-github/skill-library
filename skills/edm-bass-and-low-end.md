# EDM pillar 7: bass and low-end architecture

Goal: Build a low end with one clean mono sub on the chord roots plus a warm mid-bass layer that reads on small speakers, separated from the kick by timing, tuning and ducking.

**Category:** edm-core · pillar 7 of 17
**Research:** research/edm-patterns-report.md

**Theory:** The fundamental below about 100 Hz must stay mono and clean; harmonics from 100 Hz to 2 kHz make bass audible on small speakers. Kick and bass share 20-120 Hz, so separate them by timing, tuning and sidechain.

## Steps
1. Sub: sine (or triangle low-passed around 100 Hz), mono and centred, following the chord roots around 40-80 Hz; never distort or widen it.
2. Mid-bass layer: filtered saw, square or sampled bass, high-passed around 100-120 Hz so it adds no second sub, with gentle saturation for harmonics.
3. Lane flavours: speed garage rolling organ-like bass (sine sub plus square a fifth or two octaves up through a low-pass); trance rolling off-beat bass; house off-beat bass between kicks.
4. Pattern: off-beat or syncopated notes that start after the kick transient; or delay the bass attack 10-30 ms behind the kick.
5. Tune kick and bass to the key; check polarity and alignment by summing in mono.
6. Sidechain the bass to the kick (see pillar 8) so the kick owns each downbeat.
7. Keep everything below 120 Hz mono; check on small speakers that the bassline is still audible.
8. Melodic UK garage bassline: when the bass is the hook, hold the accompanying pads on long notes. Anchor syncopated bass notes on chord roots and swing them (the source starts at least at 66% on a 50-100% scale). Add flourishes using octaves, fifths and other chord tones, and bridge roots with short in-scale passing runs, keeping the density from turning into rapid clicking. Slow the bass envelope attack and keep a separate clean sub underneath.
9. Dispersed mid-bass: on the mid-bass layer only, add light distortion, a short note-tuned resonator and long-time multiband compression. Follow with series phase dispersers, for example at 172 Hz and 1.4 kHz, then a high-pass, a modulated phaser with soft clipping, and a roughly 5-band vocoder.
10. Cut excess upper mids from the dispersed mid-bass, optionally adding further dispersion. Recheck and high-pass after each multiband compressor if lows return; add only slight width, keep lows mono, and match output levels rather than stacking gain boosts.

## Checks
- Sub is mono, clean and centred.
- Mid layer high-passed above the sub.
- Kick and bass do not mask each other in the drops.
- Melodic garage bass flourishes use chord tones or in-scale passing notes.
- Dispersed bass texture stays above the separate clean mono sub and does not gain uncontrolled level or pitch wobble.

## Constraints
- House rule: drums enter early, about 10-12 s (by roughly the count of 8), with only the pad before them.
- House rule: melodies keep steady, fixed pitches; no pitch wobble, vibrato drift or random note choice.
- House rule: leads stay in a warm middle register (about A3-E5) or use natural sampled instruments; no shrill high synth leads.
- House rule: mixes are bright, open and energetic, never dark or muddy.
- House rule: no rapid clicking, ticking or hi-hat streams.
- House rule: lows below 120 Hz are mono; loudness about -16 to -18 LUFS (target -17); true peak at or below -1 dBTP; click scan 0.
- Grounded in research/edm-patterns-report.md (section 7, pillar 7).

Merged from 26 earlier skill ids (old ids still resolve through mcp-publish/aliases.json; full earlier text is in git history).

Added 2026-12-30: [3 Easy Steps To UK Garage Basslines](https://www.youtube.com/watch?v=D8Hn1-YSe8E) · `swung-melodic-uk-garage-bassline`.

Added 2027-01-01: [How I made a Watery Phaser Bass with Harmor | Treyx Tutorial](https://www.youtube.com/watch?v=9MCc7wbYFQU) · `dispersed-midbass-phased-texture`.
