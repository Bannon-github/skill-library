# EDM pillar 10: sampled natural instruments

Goal: Use FluidSynth with the FluidR3_GM soundfont to play natural sampled instruments (piano, Rhodes, strings, nylon guitar, flute, harp) for hooks, answers, harmony and chords, with controlled register and velocity.

**Category:** edm-core · pillar 10 of 17
**Research:** research/edm-patterns-report.md

**Theory:** Natural sampled instruments carry warm mid-register melodies without the shrillness of high synth leads; velocity shapes brightness and dynamics.

## Steps
1. Render with sample-lab sfmidi.py (FluidSynth, /usr/share/sounds/sf2/FluidR3_GM.sf2). Useful GM programs: 0 acoustic grand piano, 4 electric piano (Rhodes), 24 nylon guitar, 46 harp, 48/49 string ensemble, 73 flute.
2. Hook: piano, Rhodes, strings, nylon guitar or flute in about A3-E5.
3. Answer or harmony: a different sampled instrument in the same middle register, for example nylon guitar a third or sixth from the piano hook.
4. Chords: Rhodes or strings voiced about A3-C5.
5. Velocity: about 60-95 for hooks, 45-75 for accompaniment; avoid maximum velocity, which makes sharp attacks.
6. Soften sharp sampled attacks that trigger click detections: lower velocity, add 2-5 ms fades at note starts and ends.
7. Keep pitches fixed; do not add vibrato, pitch bend or chorus depths that audibly bend the hook.
8. High-pass sampled parts around 100-150 Hz unless they carry the bass; send to the shared reverb.

## Checks
- Hook instrument is a natural sampled instrument in the middle register.
- No sharp-attack clicks from sampled notes.
- Velocities within range.

## Constraints
- House rule: drums enter early, about 10-12 s (by roughly the count of 8), with only the pad before them.
- House rule: melodies keep steady, fixed pitches; no pitch wobble, vibrato drift or random note choice.
- House rule: leads stay in a warm middle register (about A3-E5) or use natural sampled instruments; no shrill high synth leads.
- House rule: mixes are bright, open and energetic, never dark or muddy.
- House rule: no rapid clicking, ticking or hi-hat streams.
- House rule: lows below 120 Hz are mono; loudness about -16 to -18 LUFS (target -17); true peak at or below -1 dBTP; click scan 0.
- Grounded in research/edm-patterns-report.md (section 7, pillar 10).

Merged from 14 earlier skill ids (old ids still resolve through mcp-publish/aliases.json; full earlier text is in git history).
