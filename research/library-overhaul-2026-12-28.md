# Skills Library Overhaul — 2026-12-28

Audit, deduplication and regeneration of `/workspace/skill-library`, grounded in [edm-patterns-report.md](edm-patterns-report.md) (section 7, the 17 EDM skill pillars). Done Monday, December 28, 2026.

## Before vs. after

| Measure | Before | After |
|---|---|---|
| `LIBRARY.json` entries (per-video provenance records) | 401 | 401 (kept; skill references remapped) |
| Skill records inside those entries | 396 | 396 (references now point at the revised skills) |
| Distinct skill names in entries | 77 | 72 raw names, resolving to the revised set |
| Published skills (`mcp-publish/skills/*.json`) | 33 (26 music + 7 pipeline) | 31 (17 EDM core + 7 separated music + 7 pipeline) |
| Music skill documents in `skills/` | 26 | 24 (17 EDM core + 7 separated) |
| Folded variant write-ups stored inside skills | 369 | 0 (techniques distilled into the revised steps) |
| EDM core pillars covered | 0 explicit (spread across ambient/cinematic clusters) | 17 of 17 |
| Alias entries (`mcp-publish/aliases.json`) | 390 | 409 (19 retired cluster ids added) |
| `skills/*.md` size | 4,351 lines, 678 KB | 785 lines, 53 KB |
| `mcp-publish/skills/*.json` size | 1.26 MB | 370 KB |

The 401 entries are source records (one per video or video segment), not skills, so they were kept for provenance. Three video ids appear twice because one video was split into segments covering different skills; these are not duplicates.

## What was duplicated or bloated

- Each of the 26 music cluster documents repeated its source techniques in full: a consolidated workflow followed by every folded variant with its own steps, source line and plugin-specific detail. Many variants restated the same pad, filter, reverb or arrangement advice in different words.
- Overlap between clusters was heavy: three pad clusters (supersaw, wavetable/vector, phaser/comb), two arrangement clusters, two mix/brightness clusters, and three synthesis-colour clusters (filters, FM, modulation) covered the same ground.
- Most music entries were tagged `cinematic-hybrid-synth`, reflecting the earlier ambient/cinematic focus.
- `LIBRARY.json` skill aliases for 10 older music ids pointed at intermediate ids that no longer exist.

## Revised EDM core (17 pillars, each referencing `research/edm-patterns-report.md`)

| # | Skill id | Built from |
|---|---|---|
| 1 | `edm-trend-research-and-reference-analysis` | new (report sections 2.2, 5, 6.1) |
| 2 | `edm-arrangement-and-energy-curve` | arrangement-loop-to-song-build-drop, EDM-relevant parts of arrangement-ambient-cinematic-score |
| 3 | `edm-harmony-and-chord-voicing` | harmony-chords-voicing-and-slow-motion |
| 4 | `edm-hook-and-melody-writing` | scales-modes-and-melody-writing |
| 5 | `edm-drum-groove-programming` | drum-groove-programming-swing-and-ghosts, generative-rhythm-euclidean-polyrhythm |
| 6 | `edm-drum-sound-design` | drum-synthesis-and-hybrid-percussion |
| 7 | `edm-bass-and-low-end` | bass-design-sub-reese-808-and-layering |
| 8 | `edm-sidechain-and-ducking` | sidechain-ducking-per-element |
| 9 | `edm-chord-beds-and-pads` | pad-supersaw-unison-detune-width, wavetable-and-vector-morph-pads, pad-phaser-notch-comb-movement |
| 10 | `edm-sampled-natural-instruments` | synth-strings-choir-ensemble-layers (natural sampled alternative), sample-lab FluidSynth practice |
| 11 | `edm-synthesis-colour` | filter-types-and-resonance-design, fm-pm-phase-distortion-sync-synthesis, modulation-lfo-envelope-random-routing |
| 12 | `edm-transitions-and-turnarounds` | risers-impacts-transition-fx |
| 13 | `edm-reverb-and-delay` | reverb-delay-space-and-shimmer, FX uses of granular-and-spectral-texture-design |
| 14 | `edm-stereo-and-mono-safe-lows` | stereo-width-haas-midside-mono-safe |
| 15 | `edm-mix-balance-brightness-warmth` | mix-eq-gain-staging-and-balance, brightness-and-air-at-the-source |
| 16 | `edm-mastering-and-quality-checks` | new (sample-lab stats, TARGET.md, report 6.2) |
| 17 | `edm-feedback-integration` | new (rating form + judge notes) |

Every EDM pillar lists Matt's standing house rules as constraints: drums in by about 10–12 s after a pad-only intro; steady fixed melody pitches; warm mid-register leads or natural sampled instruments; bright open mix; no rapid clicking or ticking; mono lows below 120 Hz; about −16 to −18 LUFS; true peak at or below −1 dBTP; click scan 0. Steps carry concrete ranges (BPM by lane, pad-intro bar counts, detune in cents, duck depths and releases, GM program numbers, EQ zones, reverb/delay settings).

## Kept and separated (not EDM core)

- Ambient/cinematic: `arrangement-ambient-cinematic-score`, `generative-ambient-drones-and-soundscapes`, `granular-and-spectral-texture-design`
- Brainwave/isochronic: `brainwave-binaural-isochronic-layers`
- Voice FX: `vocoder-formant-and-spectral-voice-fx`
- Generative rhythm: `generative-rhythm-euclidean-polyrhythm`
- Synthesis technique: `physical-modeling-plucks-strings-resonators`
- Pipeline tools (unchanged): distill-transcript, knowledge-graph-gap-check-skill-outline, transcript-domain-term-graph-extract, transcript-offline-machine-translate-glossary, youtube-knowledge-pipeline-router, youtube-show-transcript-track-ladder-fetch, youtube-topic-search-transcript-precheck

These were rewritten as short workflows with their distinct techniques kept and repeated variant text removed.

## Consistency changes

- 19 retired music cluster ids now resolve through `mcp-publish/aliases.json` to their revised skill, as do all 369 earlier folded skill ids. No alias chains.
- `LIBRARY.json`: entry skill references remapped to the revised ids; the 360 music entries retagged from `cinematic-hybrid-synth` to `music-production`; stale music alias targets fixed; new `skill_catalog` lists every current skill by category; merge log records the mapping.
- `mcp-publish/index.json`: count 31, rows regenerated from the published files, with category and pillar fields.
- `pipeline/compact/fold_in.py`: resolves old cluster ids through the alias table, and keeps only folded steps not already covered by the target skill, so future hunts do not rebuild the bloat.
- Earlier full text of every removed or rewritten skill remains available in git history; no backup folders were created.

## Checks

- All JSON files parse; `pipeline/quality_check_skill.py`: 31 checked, 0 failed.
- Index ids, published files and the catalog match exactly; every music skill reference in `LIBRARY.json` resolves to a live skill directly or through an alias.
- No audio files staged or committed.
