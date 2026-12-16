#!/usr/bin/env python3
"""Recipe for 2026-12-16 (E minor, 96 BPM, 4/4, 32 bars).
Skills: 32xOzCW3M78 self-running ambient set (one-shot ~60 s bipolar project MSEG fired by a dummy note at t=0, counter-moving drone-bass
vs arp brightness, inverted pad brightness, tiny slow detune; slow-RMS follower on an occasional noisy layer -> arp dry down / reverb up / drone up;
always-on true-mono drone aux with steep LP + 2-bar cutoff LFO; fast follower of the arp subtly shaping the drone; granular cloud with random
position/size/pan only, never pitch); ra-mZivYchk three-part Operator drums (snare: 200 Hz fixed body + 350 ms pitch env, looped-noise
transient at 200 Hz, white-noise tail with 100 ms fade-in, drive + soft clip, gated 100%-wet reverb chain, multiband tail shaping,
up-sweeping HP env, frequency-shifter retune to E; kick: fixed body tuned 41.2 Hz + curved pitch env, looped-noise transient at 300 Hz,
low-mid cut/100 Hz boost, soft clip); yQkspYcBuvU breakdown-and-break (drop kick, peel snare/bass/arp so all are gone by the break,
single held E root pad across the break, airy theme, 'transform' reprise: first half fades the theme, second half brings themes back)."""
import json
V = {"Em": [52, 55, 59, 64], "C": [52, 55, 60, 64], "G": [50, 55, 59, 62], "D": [50, 54, 57, 62]}
ROOT = {"Em": 40, "C": 36, "G": 43, "D": 38}
ARPN = {"Em": [64, 67, 71, 76], "C": [64, 67, 72, 76], "G": [62, 67, 71, 74], "D": [62, 66, 69, 74]}
# steady theme motif (fixed pitches): [beat, midi, beats]
LEAD = {"Em": [[0, 71, 3], [3, 67, 1], [4, 69, 2], [6, 71, 2]], "C": [[0, 72, 3], [3, 71, 1], [4, 67, 4]],
        "G": [[0, 74, 3], [3, 71, 1], [4, 67, 2], [6, 69, 2]], "D": [[0, 69, 3], [3, 66, 1], [4, 62, 4]]}
PROG = ["Em", "C", "G", "D"]
harm = [[2 * i, 2 * i + 2, PROG[i % 4]] for i in range(16)]
R = {
 "name": "Counterweight", "seed": 1216, "bpm": 96, "beats": 4, "bars": 32, "tailSec": 4.5, "category": "pad", "drumsIn": 4,
 "key": "E minor, i-VI-III-VII (Em C G D), 2 bars per chord, 4/4", "voicing": V, "roots": ROOT, "arpNotes": ARPN, "leadNotes": LEAD, "harm": harm,
 "sections": [{"n": "intro (drone + pad alone)", "b": [0, 4]}, {"n": "drive A (kick, snare, sub, FM arp)", "b": [4, 12]},
              {"n": "drive B (+ noisy layer -> follower swap)", "b": [12, 16]}, {"n": "breakdown (kick out, peel snare/bass/arp)", "b": [16, 20]},
              {"n": "break (held E root pad + drone only)", "b": [20, 22]}, {"n": "theme (airy pad + lead)", "b": [22, 26]},
              {"n": "transform (26-28 theme fades, 28-30 themes + drums return)", "b": [26, 30]}, {"n": "outro", "b": [30, 32]}],
 "mseg": {"lenSec": 60.0, "fireAt": 0.0, "shape": "sin (up, down, back), one-shot"},
 "drone": {"note": 40, "subOct": -12, "detC": [-4, 4], "msegDetC": 3.0, "lp": 520, "lpRes": 0.25, "lfoBars": 2, "lfoOct": 0.4, "msegCutOct": -0.6,
           "subLvl": 0.35, "msegSub": 0.25, "arpFollow": 0.12, "noiseFollow": 0.2, "lvl": 0.16},
 "pad": {"unisonC": [-6, 0, 6], "lp": 3200, "msegOct": -0.6, "atk": 1.0, "rel": 1.6, "introAtk": 2.0, "themeAtk": 3.5, "verbRt": 4.0, "wet": 0.35, "sideHp": 200,
         "bars": [[0, 20], [22, 32]], "lvl": 0.42},
 "rootPad": {"bars": [18, 25], "notes": [40, 52], "lp": 700, "atk": 3.0, "rel": 3.0, "lvl": 0.40},
 "arp": {"bars": [[4, 20], [28, 31]], "mask": [1, 0, 1, 1, 0, 1, 1, 0], "vel": [1.0, 0, 0.7, 0.85, 0, 0.75, 0.9, 0], "order": [0, 0, 2, 1, 0, 3, 2, 0],
         "ratio": 1.0, "index": 2.6, "ceil": 3400, "idxDec": 0.18, "atkMs": 28, "dec": 0.32, "lp": 2600, "msegOct": 0.7, "verbRt": 3.5, "send": 0.25, "lvl": 0.30,
         "peel": [19, 20]},
 "grain": {"bars": [4, 30], "rate": 12, "sizeMs": [60, 140], "posSpreadSec": 0.5, "lvl": 0.07},
 "noise": {"hits": [[12, 0], [13, 2], [14, 0], [15, 2], [24, 0], [25, 2]], "len": 1.2, "atkMs": 90, "bp": [700, 3500], "lvl": 0.10,
           "followMs": 300, "dryDuck": 0.55, "sendBoost": 1.8},
 "lead": {"bars": [[22, 28], [28, 30]], "fadeBars": [26, 28], "atk": 0.35, "rel": 0.6, "lp": 3600, "delayLvl": 0.22, "lvl": 0.26},
 "snare": {"bodyHz": 200, "pitchSemis": 12, "pitchDec": 0.35, "bodyHold": 0.05, "bodyDec": 0.10, "trHz": 200, "trPhase": 3, "trAtkMs": 10, "trDec": 0.012,
           "tailAtk": 0.10, "tailDec": 0.16, "mix": [1.0, 0.55, 0.40], "drive": 2.0, "eqLp": 3000, "hp": [80, 650], "hpSweep": 0.25,
           "shiftHz": -35.2, "verbRt": 1.6, "gateSec": 0.28, "verbLvl": 0.35, "mbMidBoost": 0.6, "mbTopDec": 0.05,
           "bars": [[4, 18], [28, 30]], "lpOut": [16, 18]},
 "kick": {"bodyHz": 41.2, "pitchOct": 2.4, "pitchTau": 0.028, "hold": 0.12, "dec": 0.10, "trHz": 300, "trPhase": 5, "trDec": 0.010, "trLvl": 0.35,
          "drive": 1.8, "eq": [[300, -4, 1.0], [100, 2, 0.9]], "bars": [[4, 16], [28, 30]], "steps": [0, 2], "extra": [[3, 2.5]]},
 "bass": {"bars": [[4, 20], [28, 30]], "steps": [0, 2], "dur": 1.9, "lp": 400, "fadeBars": [18, 20]},
 "levels": {"kick": 0.22, "snare": 0.17, "bass": 0.12}, "drumLp": 3500,
 "master": {"targetLufs": -17.0, "tpCeil": -1.5, "sideHp": 150, "verbRt": 2.5, "verbMix": 0.04, "fadeInSec": 0.05, "fadeOutSec": 4.0, "airHz": 4000, "airDb": 8.0, "lowHz": 220, "lowDb": -3.0, "presence": [1500, 3.0, 0.8], "drive": 1.2}
}
json.dump(R, open("recipe.json", "w"), indent=1); print("recipe ok")
