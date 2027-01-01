# 2027-01-01 Synth YouTube skill hunt

Retried yesterday's eight deferred videos first. YouTube again rate-limited transcript fetching; a second attempt also failed. Used previously saved YouTube-provided English transcripts, routed again against the current library. No translated sources, no ASR and no audio generated.

## Folded in (3)
All passed quality_check_skill.py --strict and novelty_check_skill.py (NOVEL, best overlap <= 0.049). Folded with pipeline/compact/fold_in.py and condensed into the main steps in Markdown and mcp-publish.

| video | skill | cluster |
|---|---|---|
| cwwOLuAuvbc | resynthesized-partial-morphing-instrument | granular-and-spectral-texture-design |
| 9MCc7wbYFQU | dispersed-midbass-phased-texture | edm-bass-and-low-end |
| KTSzOfVYDZY | master-sub-regeneration-by-diagnosis | edm-mastering-and-quality-checks |

LIBRARY.json: 410 -> 413 provenance entries. Published skill count unchanged at 31.

## Rejected
- Qj2bLCq1PA4: Mostly a promotional walkthrough of a proprietary sound library; no reproducible synthesis procedure.
- CuF7pb3Hw1E: Preset-based drop assembly with no portable sound-design recipe; adds only common drum, bass and riser arrangement steps.
- ScZIslxpYaU: Brief collection of common effects tricks. The drum-modulated vocoder is already covered by vocoder-formant-and-spectral-voice-fx; the remaining distinct fragments do not form a substantial new procedure.
- 7idR6B2UyJg: Adds harmonics to kick drums, already covered by the existing bass and mix saturation techniques.

## Deferred
- t6jLV6-etI8: YouTube transcript rate-limited or IP-blocked; not rejected.
- zAD2cYyaYQU: YouTube transcript rate-limited or IP-blocked; not rejected.
- NW-wuhNm_F4: YouTube transcript rate-limited or IP-blocked; not rejected.
- 06TYnlwlwnI: YouTube transcript rate-limited or IP-blocked; not rejected.
- DPpN-AWTxXo: YouTube transcript rate-limited or IP-blocked; not rejected.
- hNftnTn7TY8: YouTube transcript rate-limited or IP-blocked; not rejected.
- yDQ7C92REGo: YouTube transcript rate-limited or IP-blocked; not rejected.
- 8KnZP_sz-DA: YouTube transcript rate-limited or IP-blocked; not rejected.

Other cached videos screened but not decided: BkzNlz7Uuv8, HRtqWS5oqtA, TYU764RIkmE, kX-ic0o-9Ac.
