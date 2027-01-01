# EDM pillar 16: mastering and quality checks

Goal: Master the daily EDM track to the house targets and verify every technical and musical check, keeping a revision log that names the skills used.

**Category:** edm-core · pillar 16 of 17
**Research:** research/edm-patterns-report.md

**Theory:** Commercial dance masters are much louder (median about -8.7 LUFS), but streaming turns loud masters down; our delivery target is about -17 LUFS with true peak at or below -1 dBTP, keeping contrast between sections.

## Steps
1. Master chain: gentle bus saturation or glue if needed, mono below 120 Hz, gentle high shelf for air, loudness normalisation to about -17 LUFS, look-ahead limiter with ceiling leaving true peak at or below -1 dBTP.
2. Export WAV and MP3; check true peak again after MP3 encoding.
3. Checks: integrated LUFS -16 to -18; true peak <= -1 dBTP; click scan 0; side level below 120 Hz strongly negative; drumsInSec about 9-12 s; highest hook note about E5 or lower on a sampled/natural instrument; section loudness curve (drops above intro and breakdown); clean start and tail.
4. Listen for house-rule breaks the numbers miss: pitch wobble, shrill leads, clicking or ticking patterns, darkness.
5. Revise at least 5 times before judging; log each revision with what changed and which pillar skill was used.
6. After the judge's 10 improvements, do one final iteration and verify each improvement and every check again.
7. Low-end repair before final loudness processing: inspect 20-60 Hz. If sub is present but weak, raise that range gently with EQ and remove content below 20 Hz. Only if sub is almost entirely absent, generate a lower component from the detected fundamental with a sub-frequency generator, using a nearly minimal amount, a narrow low range and phase alignment; blend a strong generator through a parallel send.
8. If the master still needs small-speaker translation, generate and compress upper harmonics of the sub and blend them sparingly while comparing generated and original signals. Keep the resulting low end mono and recheck loudness and true peak.

## Checks
- All numeric checks pass on WAV and MP3.
- At least 5 revisions logged with skills named.
- All 10 judge improvements verified in the final iteration.
- Master-bus sub generation is used only for a mix missing its sub, without cancellation or a doubled low end.

## Constraints
- House rule: drums enter early, about 10-12 s (by roughly the count of 8), with only the pad before them.
- House rule: melodies keep steady, fixed pitches; no pitch wobble, vibrato drift or random note choice.
- House rule: leads stay in a warm middle register (about A3-E5) or use natural sampled instruments; no shrill high synth leads.
- House rule: mixes are bright, open and energetic, never dark or muddy.
- House rule: no rapid clicking, ticking or hi-hat streams.
- House rule: lows below 120 Hz are mono; loudness about -16 to -18 LUFS (target -17); true peak at or below -1 dBTP; click scan 0.
- Grounded in research/edm-patterns-report.md (section 7, pillar 16).

Merged from 14 earlier skill ids (old ids still resolve through mcp-publish/aliases.json; full earlier text is in git history).

Added 2027-01-01: [How to Create Punchy Sub Bass in Your Master](https://www.youtube.com/watch?v=KTSzOfVYDZY) · `master-sub-regeneration-by-diagnosis`.
