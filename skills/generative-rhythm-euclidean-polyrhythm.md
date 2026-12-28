# Generative rhythm: Euclidean patterns, polyrhythm and polymeter

Goal: Generate rhythms algorithmically with Euclidean patterns, rotations, boolean combinations, polymeter and seeded probability, for generative or polyrhythm pieces.

**Category:** generative-rhythm

**Theory:** E(k,n) spreads k hits as evenly as possible over n steps (E(3,8) = tresillo). Polymeter uses loops of different lengths that phase against each other.

**Hear it:** sample-lab/theory/rhythm_polyrhythm.py

## Steps
1. Choose a 16th grid and base pattern E(k,n); rotate to move the accent.
2. Layer 2-8 Euclidean generators mapped to drums or scale notes; combine with OR/XOR/AND.
3. Use different loop lengths (for example 16, 12, 7 steps) for polymeter.
4. Add seeded chance rests or accents so results are repeatable.
5. Constrain to the scale and 1-2 octaves; print to MIDI and edit by ear.
6. For EDM daily tracks, do not use random note or accent choice on melodies (house rule: steady melodies), and avoid dense rapid patterns that sound like clicking.

## Checks
- Seed reproduces the pattern.
- Output edited by ear.

## Constraints
- Portable recipe; original synthesis, no preset or sample-pack copies.
- Not part of the EDM core; use for ambient, cinematic, generative or specialty work.

Merged from 6 earlier skill ids (old ids still resolve through mcp-publish/aliases.json; full earlier text is in git history).
