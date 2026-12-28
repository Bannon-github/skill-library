# Binaural and isochronic tone layers under music (audio construction only)

Goal: Build binaural (left/right frequency difference) and isochronic (gated carrier) layers under music: carrier in key, beat or pulse rate, smooth gating, fades. No health claims.

**Category:** brainwave-isochronic

**Theory:** A binaural beat equals the left/right frequency difference and needs headphones; an isochronic tone is amplitude gating audible on speakers. Raised-cosine edges avoid clicks.

**Hear it:** sample-lab/theory/entrainment_tones.py

## Steps
1. Choose a carrier in the song key (for example C5, 523.25 Hz) and a rate (for example 10 Hz, 14-18 Hz, 40 Hz).
2. Binaural: left = carrier, right = carrier + rate; optional octave layers.
3. Isochronic: gate a sine carrier at the rate with raised-cosine edges (about 4-10 ms); verify the rate in 20 s windows.
4. Music bed: slow pad, long reverb; notch the bed at the carrier pitch so the pulse stays clear.
5. Fade the layer in and out over 10-30 s; keep it 10-20 dB below the music.
6. Do not make health or cognitive claims in titles or text.

## Checks
- Pulse rate measured as intended.
- No gating clicks.

## Constraints
- Portable recipe; original synthesis, no preset or sample-pack copies.
- Not part of the EDM core; use for ambient, cinematic, generative or specialty work.

Merged from 12 earlier skill ids (old ids still resolve through mcp-publish/aliases.json; full earlier text is in git history).
