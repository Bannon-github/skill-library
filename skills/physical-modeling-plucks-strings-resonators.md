# Physical modeling: plucked strings, resonators and modal banks

Goal: Synthesize plucked, bowed, struck and resonant instruments by exciting delay lines, comb filters and modal resonator banks.

**Category:** synthesis-technique

**Theory:** A delay line of length 1/f with a low-pass in its feedback loop behaves like a string; loop gain sets sustain and excitation brightness sets pick hardness.

**Hear it:** sample-lab/theory/karplus_strong.py

## Steps
1. Excitation: short noise burst (pluck), continuous filtered noise (bow) or click/mallet (strike).
2. Resonator: key-tracked delay/comb tuned to the note (Karplus-Strong), or a modal bank with material-specific partial ratios.
3. Damping: low-pass in the loop, feedback 0.99-0.999; faster decay for high harmonics.
4. Brightness: pre-filter the excitation; velocity controls brightness and amplitude.
5. Body: parallel combs or EQ for instrument body.
6. Keep modeled plucks in tune and steady; for EDM hooks prefer sampled natural instruments (pillar 10).

## Checks
- Modeled notes are in tune.
- Decays are natural without clicks.

## Constraints
- Portable recipe; original synthesis, no preset or sample-pack copies.
- Not part of the EDM core; use for ambient, cinematic, generative or specialty work.

Merged from 7 earlier skill ids (old ids still resolve through mcp-publish/aliases.json; full earlier text is in git history).
