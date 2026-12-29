# 2026-12-29 Synth YouTube skill hunt

Mode: EDM pillar library from research/library-overhaul-2026-12-28.md. Searched YouTube with yt-dlp and routed 8 previously unhandled videos through pipeline/route.py. All transcripts were YouTube-provided English transcripts; none translated. No ASR and no audio generated.

## Folded in (5)
All five passed quality_check_skill.py (clean) and novelty_check_skill.py (NOVEL, best overlap <= 0.078). Folded with pipeline/compact/fold_in.py, then condensed into the main steps of each pillar in both Markdown and mcp-publish, keeping the overhaul layout without separate variant write-ups.

| video | skill | pillar |
|---|---|---|
| ONBw9mlWfF0 | hook-triggered-dynamic-eq-unmasking | edm-mix-balance-brightness-warmth |
| PM6OKUBdrkI | tuned-interlocking-low-high-tom-groove | edm-drum-groove-programming |
| -gHvQTGi5bk | common-tone-bridge-between-distant-minor-elevenths | edm-harmony-and-chord-voicing |
| chODW5F1kR4 | resampled-filter-delay-transition-from-own-track | edm-transitions-and-turnarounds |
| aMZubnEfueg | fake-drop-teaser-before-main-drop | edm-arrangement-and-energy-curve |

LIBRARY.json: 401 -> 406 provenance entries. Published skill count unchanged at 31.

## Rejected (3)
- CfAe0MtahmQ: thin, garbled overview.
- Rz6BBcYlsJA: vague multiband mastering demonstration without concrete settings.
- x30b__SO8cA: duplicate drop and drum variation advice.

No carry-overs.
