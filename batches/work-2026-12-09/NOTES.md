# 2026-12-09 morning hunt (Synth YouTube skill hunt)

Mode: compact library (fold-in). 6 new techniques passed `quality_check_skill.py` (all OK/clean) and `novelty_check_skill.py` (all NOVEL, best local overlap 0.047-0.092), folded with `pipeline/compact/fold_in.py`. LIBRARY.json 337 -> 343 (merge_log batch `2026-12-09-morning-hunt`); `mcp-publish/index.json` refreshed (33 cluster skills). Transcripts: YouTube-provided captions only (router track ladder; the carry-over via yt-dlp `en-orig`, converted by `vtt2raw.py`); none translated; no ASR.

Carry-over: 5e0zB8jhYxw ("The Secret to Successful Musical Transitions") fetched on the first try today (en-orig captions, 2715 words; the `en` track gave HTTP 429 but en-orig was saved). Router: CANDIDATES_READY, outline span 3:47-18:12. Folded (see below).

Search: search.sh over queries.txt (10 queries) -> search.out; round 2 (3 queries) -> search2.log. Router: route_carry.log, route1.log, route2.log, route3.log. All routed videos CANDIDATES_READY except jd6mpwAU5sU (no candidate outline).
Distilled: make_skills.py (6 skills). Rejected notes: rejected.py (23 x distilled/<id>/REJECTED.md).

## Folded in (6)
| video | skill (short) | cluster |
|---|---|---|
| 5e0zB8jhYxw (carry-over) | mood-transition: staggered overlap (keep / bring in / take out), texture carried on, swell masks the change, motif restated in new mode, ritardando into free time, held pedal note as 'safe place' | arrangement-ambient-cinematic-score |
| VE_QE5D291s | melody-first beat arrangement: intro 8 / hook 16 / verse 16 / drumless bridge 8, inverse density arc hook vs verse, slice chops at section edges, melody-only outro | arrangement-loop-to-song-build-drop |
| bIlkXq3r6_w | seamless music loops, five methods: dry one-file, end tail moved to start, first-playthrough + infinite loop, short intro + loop, post-exit tail overlap | generative-ambient-drones-and-soundscapes |
| MImRVsZqRjk | ambience loop: zero-crossing start (both channels), muted guide copy, reclaim preceding audio, crossfade, trim at guide, test seam + in engine | generative-ambient-drones-and-soundscapes |
| ndG-6-vONNc | realistic kick: near-field falling sine + very short noise-FM click; far-field 100-200 Hz decaying sine noise-FM boomy burst; tiny delay + Haas on far-field | drum-synthesis-and-hybrid-percussion |
| fOZvAyiQgd4 | trailer drum mix: shorten low-drum sample decay (~7 s -> ~2.5 s), blend close/room/hall/LFE mics, stage spread, dynamic EQ on a harsh band | drum-synthesis-and-hybrid-percussion |

Preferences applied: early-drums rule and steady-pitch / no-clicking rule in all six; swell FX noted as sustained (not clicking); MP3-padding note marked (ours).

## Rejected (23), notes in distilled/<id>/REJECTED.md
- Covered: C3xRCSp6P2E (transitions, same difference-list method), 7LNNKpU2Z34 (binaural rack), EE1CqVWq0vc (binaural app, skipped before), F1PelllSndI, _45zGTQycEo, aL42TKw3J4I, VbciHx-3nJM (generic evolving/layered pads), _R6NW2v93bg (basic loop editing), lxjWGp4egFU (drum-bus compression punch), IcFEVozEgEw, nhN1urALopY (drone stretch / noise drone)
- Thin: 6nckfTaaNXs (loop-selection mindset)
- Advice-only: hXeX031w-6Q (tension/release levers), L9kuxISxOVo (spectrum parts, mixing-service pitch)
- Promo / product demo: HnGSW6gGuSE (template), n6jT7xnJx6Y (riser plugin), Xg5VrhX4K6k (library), pNXhKwtKafI (transient shaper), C40Ju6czKKE (library)
- Off-topic/off-target: ANdLOY4rW04 (camera composition), TKU2sYP4DKE (motif, classical), tzfzkTAQsnE (film SFX)
- No procedure: jd6mpwAU5sU (isochronic listening guide; garbled band ranges)

## Seen, not reviewed in depth (left open)
- N3L7UeMk4sk ("How to Write EPIC Cinematic Percussion", 31 min, 22 tips): possible delta = register logic (sparse low accents, denser high rhythms, combine them), one focus instrument, upbeats to build energy, 20 ms track delay for slow-attack hits. Uses a timing randomizer for humanising (keep timing-only; Matt dislikes pitch wobble).
- ixwUbj01dtY ("Create movement with rhythmic modulation"): drawable step-sequencer modulator on filter + delay dry/wet for ghost notes; near our step-LFO modulation variants; gated/staccato texture risks clicking.

## No captions
- None new today.

## Carry-overs
- None (5e0zB8jhYxw resolved).

## Priority gaps
- Song structure/arrangement: NEW (5e0zB8jhYxw transitions, VE_QE5D291s blueprint).
- Loops: NEW (bIlkXq3r6_w, MImRVsZqRjk).
- Drums: NEW (ndG-6-vONNc noise-FM kick, fOZvAyiQgd4 trailer drum mix).
- Brainwave/isochronic: still open (HnGSW6gGuSE template promo, 7LNNKpU2Z34 binaural covered, jd6mpwAU5sU listening guide).
- Phaser pads: still open (only optional phaser mentions in aL42TKw3J4I / VbciHx-3nJM / _45zGTQycEo).
- Brightness: still open (only product/vocal exciter demos, mixing-concept video).
- Punchy bass: still open (bass hits were mixing/drum-bus items covered before).

pre-fold-backup/: LIBRARY.json, index.json, aliases.json, and the 4 touched cluster json + md files before folding.
Nothing committed or pushed; no messages sent.
