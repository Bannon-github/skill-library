# EDM pillar 13: space with reverb and delay

Goal: Place EDM layers in a shared, bright but controlled space using send reverbs with pre-delay and tempo-synced filtered delays, with depth changing by section.

**Category:** edm-core · pillar 13 of 17
**Research:** research/edm-patterns-report.md

**Theory:** Pre-delay keeps the dry attack clear; low-cut and high damping on returns keep lows clean and tails smooth. Synced delays (dotted eighth, quarter) add depth without clutter.

## Steps
1. Use two send returns set to 100% wet: a short room (0.5-1 s decay) for drums and one hall/plate (2-4 s) shared by hook, chords and pads. Blend depth with send and return levels, keeping the kick and sub out of the shared hall.
2. Pre-delay the hook's reverb by 10-40 ms. Low-cut returns at 150-300 Hz and make the lows below 120 Hz mono; keep tails open and bright without hiss.
3. Delay the hook by a dotted eighth or quarter: quarter = 60000/BPM ms; dotted eighth = 45000/BPM ms. At 128 BPM these are about 469 ms and 352 ms. Use 25-45% feedback and ping-pong for width; high-pass the return near 300 Hz and low-pass at 4-6 kHz. Keep delay modulation off so the fixed hook pitch stays steady.
4. Delay throws: raise the delay send only for the last hook note of an 8-bar phrase, then return it to its normal level while leaving the echoes to decay. Use the echoes as the response in the gap before the next phrase.
5. Depth by section: use the short end of the hall range (about 2 s) and reduce sustained chord and pad sends in drops; use 3-4 s in breakdowns, entering the shorter setting on the drop downbeat. Keep the pad-only intro smooth and free of duck pumping.
6. If the mix gets washy, first lower the sends. If the hook is still masked, duck the reverb return from the dry hook by 3-6 dB with a smooth recovery; use the kick to duck only the low band of a return (pillar 8).
7. Render past the final note until the tails are inaudible, then fade the last samples. Use the longest reverb decay as a first estimate (about 4 s); delay at feedback f loses about -20*log10(f) dB per repeat, so 45% feedback drops about 7 dB per repeat and needs roughly nine repeats to reach -60 dB.

## Checks
- Hook stays clear (pre-delay, filtered returns).
- Tails end cleanly.
- Breakdowns are more spacious than drops.
- Delay repeats land on the chosen dotted-eighth or quarter-note grid.
- Send returns are 100% wet and tails do not add low-frequency stereo content below 120 Hz.
- Hook pitch remains steady through reverb and delay.

## Constraints
- House rule: drums enter early, about 10-12 s (by roughly the count of 8), with only the pad before them.
- House rule: melodies keep steady, fixed pitches; no pitch wobble, vibrato drift or random note choice.
- House rule: leads stay in a warm middle register (about A3-E5) or use natural sampled instruments; no shrill high synth leads.
- House rule: mixes are bright, open and energetic, never dark or muddy.
- House rule: no rapid clicking, ticking or hi-hat streams.
- House rule: lows below 120 Hz are mono; loudness about -16 to -18 LUFS (target -17); true peak at or below -1 dBTP; click scan 0.
- Grounded in research/edm-patterns-report.md (section 7, pillar 13).

Merged from 33 earlier skill ids (old ids still resolve through mcp-publish/aliases.json; full earlier text is in git history).

Revised 2026-12-31 using research/edm-patterns-report.md (sections 3.7, 3.8, 4.4, 4.7). Additional timing and level ranges are starting defaults; adjust them by listening.
