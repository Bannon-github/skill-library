# 2026-12-30 Synth YouTube skill hunt

Searched YouTube with yt-dlp, skipped previously processed or rejected videos, and routed 8 new videos through pipeline/route.py. All transcripts were YouTube-provided English transcripts; none translated. No ASR and no audio generated.

## Folded in (4)
All four passed quality_check_skill.py --strict (clean) and novelty_check_skill.py (NOVEL, best overlap <= 0.100). Folded with pipeline/compact/fold_in.py, then condensed into the main steps of each pillar in both Markdown and mcp-publish, keeping the overhaul layout.

| video | skill | pillar |
|---|---|---|
| pQP0TFP2V40 | band-limited-drum-width-and-mid-only-mix-compression | edm-stereo-and-mono-safe-lows |
| eh5glnKEjoo | loudness-matched-reference-spectrum-overlay | edm-mix-balance-brightness-warmth |
| D8Hn1-YSe8E | swung-melodic-uk-garage-bassline | edm-bass-and-low-end |
| hz2GuqSfiBY | harmonic-and-textural-spacing-in-drop-exchanges | edm-arrangement-and-energy-curve |

LIBRARY.json: 406 -> 410 provenance entries. Published skill count unchanged at 31.

## Rejected (4)
- 1pSSD1aSho8: selected outline contains only setup steps.
- Jx32vNC9pus: thin transient-shaping demonstration.
- tRDJRCoDXPg: thin, mostly overlapping drum-bus demonstration.
- Phs51IiTSOo: router produced no outline spans; not distilled.

No carry-overs.
