# Granular and spectral texture design

Goal: Turn short sources into sustained, evolving textures with grain size, density, position, spray and freeze, plus spectral blur, freeze and extreme time-stretch.

**Category:** ambient-cinematic

**Theory:** Grains of 20-200 ms with smooth windows overlap into a continuous tone; freezing position sustains one spectrum.

**Hear it:** sample-lab/theory/granular_cloud.py

## Steps
1. Pick a source with clear harmonic content (pluck chord, piano, voice, field recording).
2. Grain size 40-150 ms, density 20-80 grains/s, Hann or Gaussian window.
3. Move position slowly through the source, or freeze at one spot for infinite sustain.
4. Pitch spray only in octaves or fifths; stereo spray for width.
5. Spectral: blur or freeze frames, or stretch 8-50x for tonal drones; layer with the dry source.
6. Finish with filter and reverb, kept under the main elements.
7. Spectral partial morphing: analyze two tonal notes you own, raise the analysis threshold to see each fundamental and its harmonics, and untrack uncertain short detections. Load both analyses into a partial resynthesizer, disable looping, and connect key-down to the gate and MIDI pitch to the played pitch.
8. Morph the two resynthesized sounds by changing partial amplitudes and frequencies together. Add polyphony (the source tests 5 voices, then 10) and an ADSR gated by key-down; for an atmospheric version extend the release toward 4 s and add feedback-delay-network reverb with more size, more wetness and less damping.

## Checks
- Texture is continuous without grain clicks.
- Pitches stay in key.
- Resynthesized voices follow fixed MIDI pitches, morph between the two analyzed timbres, and respond to both playback and envelope gates.

## Constraints
- Portable recipe; original synthesis, no preset or sample-pack copies.
- Not part of the EDM core; use for ambient, cinematic, generative or specialty work.

Merged from 18 earlier skill ids (old ids still resolve through mcp-publish/aliases.json; full earlier text is in git history).

Added 2027-01-01: [DJW Audio: Morolith - Spectral Analysis Introduction Tutorial](https://www.youtube.com/watch?v=cwwOLuAuvbc) · `resynthesized-partial-morphing-instrument`.
