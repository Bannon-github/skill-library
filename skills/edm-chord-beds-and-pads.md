# EDM pillar 9: chord beds and pads

Goal: Build warm, wide EDM chord beds and pads from sampled Rhodes/strings plus a softly filtered supersaw bed with static detune, adding movement through filters rather than pitch.

**Category:** edm-core · pillar 9 of 17
**Research:** research/edm-patterns-report.md

**Theory:** Detuned voices beat at the difference of their frequencies; 5-9 voices at 10-25 cents give a chorus-like shimmer. Static detune widens without wobbling pitch. Filter and wavetable motion change timbre, not pitch.

## Steps
1. Layer a sampled chord instrument (Rhodes, strings, or piano) with a supersaw bed. Put chord voices around A3-C5, leaving the hook's register clear where possible, and balance the sampled layer against the synth so the bed sits below the hook.
2. Supersaw: 5-9 voices (odd count keeps a centre voice), static detune 10-25 cents (up to about 50 only for a trance supersaw). Spread the outer voices across stereo and keep the centre voice centred.
3. Filter: 12/24 dB low-pass, cutoff about 1.5-4 kHz. Move cutoff with a slow LFO or automation at 0.05-0.3 Hz or per phrase; open toward 3-4 kHz in drops and start around 1.5-2 kHz in builds, without making the bed dark.
4. Amp envelope: pads use 0.3-1.5 s attack and 1-3 s release. Use the longer end in the intro and breakdown; shorten releases toward 1 s in drops so chord changes and stabs stay distinct. Chord stabs use a short decay (start at 100-400 ms) with smooth 3-5 ms edges.
5. Arrange the bed by section: pad alone in the intro until drums enter around 10-12 s; held chords or stabs in the groove; rhythmic offbeat or eighth-note stabs in drops; open, sustained pads in the breakdown. For French-house flavour, open the low-pass over a 4-bar phrase.
6. Optional notch movement: slow phaser (4-8 stages, 1-2 bar cycle, shallow depth) on pads. Use a phaser without pitch modulation, and fix detune values per voice; never apply vibrato, pitch LFOs or random pitch offsets to beds or chords.
7. Finish: high-pass beds at 150-250 Hz, mono everything below 120 Hz, and cut 250-500 Hz only if the bed muddies the mix. Duck 3-6 dB to the kick (pillar 8). Check mono once across the whole bed, including any phaser, and reduce width if it thins.

## Checks
- Detune is static; no audible pitch wobble.
- Bed is warm but bright enough, not dark.
- Width collapses cleanly in mono.
- Bed sits below the hook, with little energy below 150 Hz.
- Pad releases and filter settings change with the section without clicks.

## Constraints
- House rule: drums enter early, about 10-12 s (by roughly the count of 8), with only the pad before them.
- House rule: melodies keep steady, fixed pitches; no pitch wobble, vibrato drift or random note choice.
- House rule: leads stay in a warm middle register (about A3-E5) or use natural sampled instruments; no shrill high synth leads.
- House rule: mixes are bright, open and energetic, never dark or muddy.
- House rule: no rapid clicking, ticking or hi-hat streams.
- House rule: lows below 120 Hz are mono; loudness about -16 to -18 LUFS (target -17); true peak at or below -1 dBTP; click scan 0.
- Grounded in research/edm-patterns-report.md (section 7, pillar 9).

Merged from 56 earlier skill ids (old ids still resolve through mcp-publish/aliases.json; full earlier text is in git history).

Revised 2026-12-31 using research/edm-patterns-report.md (sections 3.2, 4.3, 4.4, 6.3). Additional timing and level ranges are starting defaults; adjust them by listening.
