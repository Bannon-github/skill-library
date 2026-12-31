# 2026-12-31 Synth YouTube skill hunt

Searched YouTube with yt-dlp across 16 topics, skipped previously processed or rejected videos, and selected 8 new candidates. YouTube returned rate-limit/IP-block errors for transcript fetching. A second attempt through the normal router also failed. No transcripts were obtained, and no videos were rejected on content. No ASR and no audio generated.

## Deferred for a later hunt (not rejected)
- t6jLV6-etI8: French disco house. The router labelled this STOP_no_transcript_asr_flagged, but caption tracks were listed and fetching them was rate-limited; added to the local deferred queue.
- zAD2cYyaYQU: vibraphone and marimba synthesis.
- NW-wuhNm_F4: synthesized hand percussion.
- 06TYnlwlwnI: house organ chords.
- DPpN-AWTxXo: additive synthesis.
- hNftnTn7TY8: Afro house drums.
- yDQ7C92REGo: clipping and oversampling.
- 8KnZP_sz-DA: linear-phase EQ.

## Minimum-value fallback: revised 4 existing skills
Synchronized Markdown and mcp-publish, using research/edm-patterns-report.md. Additional ranges are marked as starting defaults.

- edm-sidechain-and-ducking: added trigger handling, tempo-aware timing, dB-to-depth conversion, multiband defaults and section-specific depths.
- edm-reverb-and-delay: added wet-return setup, delay-time formulas, throw automation, section-specific decays, return ducking and tail-length calculation.
- edm-chord-beds-and-pads: merged repeated pitch and mono checks, added voicing and envelope defaults, and defined the bed for each section.
- edm-transitions-and-turnarounds: mergedrepeated build restrictions, protected the pad-only intro, and added swell, gap and breakdown defaults.

LIBRARY.json remains at 410 provenance entries; published skill count remains 31. Only timestamps changed in LIBRARY.json and mcp-publish/index.json.
