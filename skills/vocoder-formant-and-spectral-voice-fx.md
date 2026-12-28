# Vocoder, formant and spectral voice effects

Goal: Create vocal-like textures with vocoders, formant filters, formant shifting and frequency-shifted harmonic layers.

**Category:** voice-fx

**Theory:** Formants are fixed resonant peaks that define vowels independent of pitch; a vocoder imposes the modulator's band envelopes on a carrier's spectrum.

**Hear it:** sample-lab/theory/formant_vowels.py

## Steps
1. Carrier: harmonically rich synth (saw, supersaw); modulator: voice, drums or a nature bed.
2. Vocoder: 16-32 bands for intelligibility; set band decay/release and formant shift.
3. Or use formant band-pass peaks for vowel colours, or frequency-shift by harmonic multiples for clean layers.
4. Transform chain: pitch, formant, saturation, key-tuned peak, low-pass to push it back.
5. Blend dry for intelligibility and EQ out mud.

## Checks
- Vocal-like texture is intelligible or clearly coloured as intended.
- No mud or harsh peaks.

## Constraints
- Portable recipe; original synthesis, no preset or sample-pack copies.
- Not part of the EDM core; use for ambient, cinematic, generative or specialty work.

Merged from 5 earlier skill ids (old ids still resolve through mcp-publish/aliases.json; full earlier text is in git history).
