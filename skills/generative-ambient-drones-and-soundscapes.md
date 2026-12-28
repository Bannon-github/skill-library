# Generative ambient drones and soundscapes

Goal: Build self-playing ambient pieces from noise beds, tonic drones, slow sine pads, seeded scale-locked loops and seamless bar-length pad loops.

**Category:** ambient-cinematic

**Theory:** Generative music combines rules with controlled randomness; loops of different lengths and probabilities rarely line up, so the piece evolves, while a tonic drone keeps it in key.

**Hear it:** sample-lab/theory/granular_cloud.py

## Steps
1. Foundation: reverbed noise bed or generative wind (filtered noises with slow LFOs) plus a tonic drone.
2. Pad: slow sine pad (root, octave, fifth+octave) with slow cross-modulation and steady pitch.
3. Loops: several scale-locked note loops with different lengths and per-note probability; use a fixed seed.
4. Clip pools: weighted choice of the next clip, including silence clips.
5. Seamless pad loops: make loops 2, 4 or 8 bars long, join with a short equal-power crossfade (about 400 ms) instead of fades to silence, and hide repetition with modulation that does not repeat with the loop.
6. Sparkle: occasional high scale notes and air noise at low level.
7. Mix: each layer in its own range, long reverb, slow autopan.

## Checks
- Loop seams show no level dip or click.
- Fixed seed reproduces the piece.

## Constraints
- Portable recipe; original synthesis, no preset or sample-pack copies.
- Not part of the EDM core; use for ambient, cinematic, generative or specialty work.

Merged from 20 earlier skill ids (old ids still resolve through mcp-publish/aliases.json; full earlier text is in git history).
