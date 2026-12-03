# Morning synth YouTube hunt: 2026-12-03

Mode: compact library (fold-in). All 5 new skills passed `quality_check_skill.py` (clean) and `novelty_check_skill.py` (NOVEL, best local overlap 0.031-0.101), folded with `pipeline/compact/fold_in.py`. LIBRARY.json 319 -> 324 (merge_log batch `2026-12-03-morning-hunt`; second YtGqFx2W_FQ skill has its own entry `cinematic-synth-YtGqFx2W_FQ-2`); `mcp-publish/index.json` refreshed (33 skills), aliases updated. Transcripts: YouTube-provided captions only (direct yt-dlp, `en-orig`), converted by `batches/work-2026-12-03/vtt2raw.py`; no ASR. Carry-over VP3OmHcvMew fetched first try.

Searches: 10 queries (2 rounds). Fetches: 11 tries over 9 videos (6 transcripts, 2 no captions, 1 still rate-limited).

## Folded in (5)
| video | skill (short) | cluster | goal |
|---|---|---|---|
| VP3OmHcvMew (carry-over) | industrial-cinematic-drum-loop-... | drum-synthesis-and-hybrid-percussion | Three plain hits -> industrial cinematic loop: -24 st repitch + long fades, key-tuned boom, 3-band distortion (136 Hz / 746 Hz / 2.23 kHz) on mids+highs only, pipe resonator on snare tuned to key, 12.8 s reverb at ~7% wet, bus multiband drive incl. lows, OTT, parallel comp 6:1 at 31%, soft-clip glue, render. |
| YtGqFx2W_FQ | ambient-fantasy-aaabaa-incremental-complexity-... | arrangement-ambient-cinematic-score | Skyrim-style 6-phrase A A A B A A form at ~60 BPM: no full triad until cadence, voices added every 2 bars, pedal + 2 ostinati, theme B with root bass and open voicing, full return, reverse drop-out crossfading into pads; strings/choir/root+fifth pad. |
| YtGqFx2W_FQ | epic-two-chord-idea-period-abac-sentence-aabc-... | harmony-chords-voicing-and-slow-motion | Two-chord cell (common tone) expanded by period ABAC / sentence AABC, triads only, rule-of-cool voicing, top line as pseudo-melody, half cadence; minor = night, major = day. |
| VRq4PzW4ztU | phaser-pad-stereo-and-dynamics-delta-... | pad-phaser-notch-comb-movement | Phaser (not flanger) for softer sweeps; feedback polarity flip; L/R LFO phase offset vs "spin" (two close slow rates); spread modulation with static centre; slow envelope follower tracking pad swells; warmth stage. |
| JUz2rnmJ8Zo | plain-progression-to-emotional-cue-... | harmony-chords-voicing-and-slow-motion | Play less / hold the one chord; quality swaps (major V -> minor i, major I release, chord built on a shared note, mixolydian turnaround); soft piano + reverb ducked by the dry piano; drone; slow morphing textures. |

Matt's preferences applied: VP3OmHcvMew's random-LFO kick pitch (per 1/4 note) left out; its dotted-1/8 "glitchy" feedback delay made optional with a low-passed feedback path and a no-ticks rule. VRq4PzW4ztU: flanger/doubler delay modulation (pitch movement) and the fast LFO2 wobble left out. JUz2rnmJ8Zo: crackling ice textures flagged as click risk; sponsored library names dropped. Early-drums rule added to all.

## Rejected (2), notes in distilled/<id>/REJECTED.md
- 732rgWdGGms: mostly comedy/history; the binaural procedure is already in `brainwave-binaural-isochronic-layers`.
- DBMb1GcEMQI: thin phaser parameter tour (689 words), covered.

## No captions (2)
- lXlTsgeeG4A ("Dark Ambient Music Needs Zero Chords")
- PRznTghfmQc ("Isochronic Bass Tutorial {Ableton Live}"): would have filled the isochronic gap; no captions at all.

Skipped at triage: veMIOXVSJZU (transition listicle, skipped 11/11-11/12), 7LNNKpU2Z34 (binaural for healing, skipped 11/09), Om3zB35xxTo, tqtGlmpLiRc (science explainers), 9QzrmWWuDU4, urMY1RmKhK0 (hour-long tone tracks), HRCuzq0qBuQ, sDgz1X6vBjY, xV47VjICEbk, tXE_yRFGFf8 (product/listener guides), mxhWBTsJbSw, zYYtvQayXHc, qOAhbI4Ctlc (basic binaural, covered), jdyPPAsqxxM, _45zGTQycEo, F7H9lL1Drlo, bZjzOSqWn1s (generic pads / device basics), Do_UN0pVsJk, zSFZT79qiug, NGrv4J7V7DM, Q5IDqLD3nHI, xjjuFLtrpJo, 9dqQpCAPe6A (psytrance/bass/presets), RLS02-By0tc, I66_LmOTlSk, byZFpzg5LFI, EvTcHTCLRg0, Wcxw3BPSt3A, HjKnNVucsbI, 2d3Fu9vuPPI, ebSTdCWZoVU, 0Hc8bmEaCqM, 39TxW41u_68, _ot-ZSQxgyo (off-scope).

## Carry-overs
- XiuEzb7ze4E ("FM7 Binaural Composing Brainwave Entrainment Harmony", 9.5 min): rate-limited twice; possible brainwave-harmony source.
- Possible later (from 12/02): xGDrpGEfExo, spaqBr-cCFw, uUOXzvOa7po, ndG-6-vONNc, TfwO3el-i1A, WZXXOkZ4-MM, kzkDoBupXKM.

## Gaps still open
- Pure phaser pads: partly addressed (stereo/spin/envelope-follower delta from a device explainer), but still no dedicated phaser-pad build tutorial.
- Isochronic/brainwave production how-to: still no captioned tutorial (best candidate PRznTghfmQc has no captions); isochronic gate-rate ramp remains in-house.
- Ambient arrangement strengthened (AAABAA incremental-complexity template); drums: industrial multiband-distortion chain added.
