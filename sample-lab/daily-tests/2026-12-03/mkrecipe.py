#!/usr/bin/env python3
"""Recipe for 2026-12-03 'Clearing Notch' (E minor, 80 BPM, 24 bars = AAABAA x 4-bar phrases)."""
import json, sys
# 6-voice voicings: [top(pseudo-melody), line2 root/5th, line3 root/5th double, v4 third, v5, v6]
V = {"Em": [71, 64, 59, 67, 52, 47], "C": [72, 67, 60, 64, 55, 48], "B": [71, 66, 59, 63, 54, 47],
     "Cb": [72, 67, 60, 64, 55, 48], "D": [74, 69, 62, 66, 57, 50], "E": [76, 71, 64, 68, 59, 52], "Ef": [71, 64, 59, 68, 52, 47]}
ROOT = {"Em": 40, "C": 36, "B": 35, "Cb": 36, "D": 38, "E": 40, "Ef": 40}
A = [("Em", 2), ("C", 1), ("B", 1)]            # hold i 2 bars, C built on shared E/G, major V before i (JUz2rnmJ8Zo)
B = [("Cb", 1), ("D", 1), ("E", 1), ("D", 1)]  # theme B: tonic returns MAJOR (clouds cleared) + mixolydian bVII turnaround
A6 = [("Em", 2), ("C", 1), ("Ef", 1)]          # last A ends on the major tonic
form = [A, A, A, B, A, A6]
chords = []; b = 0
for ph in form:
    for n, L in ph: chords.append([b, b + L, n, V[n], ROOT[n]]); b += L
# voice activity per bar (AAABAA incremental complexity, compressed: a voice per bar instead of per 2 bars)
act = []
for bar in range(24):
    p = bar // 4; k = bar % 4
    if p == 0: a = [1, 1, 1, 1 if k == 3 else 0, 0, 0]                 # P1: 3 voices, no full triad until last bar
    elif p == 1: a = [1, 1, 1, 1, 1 if k >= 1 else 0, 1 if k >= 2 else 0]   # P2: v4 bar1, v5 bar2, v6 bar3
    elif p == 2: a = [1, 1, 1, 1, 0, 0]                                 # P3: chords + pedal + 2 ostinati
    elif p == 3: a = [1, 1, 1, 1, 0, 0]                                 # P4: B, wide voicing (line3 -1 oct), roots in bass
    elif p == 4: a = [1, 1, 1, 1, 1, 1]                                 # P5: all six from bar 1
    else: a = [1, 1, 1, [1, 1, 1, 0][k], [1, 0, 0, 0][k], [1, 0, 0, 0][k]]   # P6: reverse drop-out
    act.append(a)
R = {"name": "Clearing Notch", "seed": 1203, "bpm": 80, "bars": 24, "tailSec": 3.0, "category": "pad", "key": "E minor", "drumsIn": 4,
     "chords": chords, "act": act,
     "sections": [{"n": "P1 A", "b": [0, 4]}, {"n": "P2 A", "b": [4, 8]}, {"n": "P3 A", "b": [8, 12]}, {"n": "P4 B", "b": [12, 16]}, {"n": "P5 A", "b": [16, 20]}, {"n": "P6 A", "b": [20, 24]}],
     "wideBars": [12, 16], "pans": [0.0, -0.75, 0.75, -0.5, 0.5, 0.0],
     "strings": {"atk": 0.7, "rel": 1.4, "detuneC": 6, "sawMix": 0.65, "hp": 110, "xfadeMs": 450},
     "phaser": {"stages": 8, "fc": 900, "envOct": 0.8, "envAtk": 0.9, "envRel": 1.8, "spreadOct": 2.2, "spreadMod": 1.2,
                "rateBarsL": 4.0, "rateBarsR": 4.6, "fb": -0.45, "mix": 0.6, "warmLp": 7000, "drive": 1.3},
     "piano": {"atk": 0.025, "lp": 2600, "dec": 2.2, "verbRt": 7.0, "verbMix": 0.55, "duckDepth": 0.75, "duckRelMs": 450},
     "drone": {"notes": [40, 47, 52, 59, 64], "lp": 1400, "air": 0.012},
     "pedal": {"note": 76, "bars": [[8, 12], [20, 23]]},
     "ost": {"bars1": [[8, 13], [20, 21]], "bars2": [[8, 13], [20, 22]], "fadeOut": [12, 16]},
     "atmos": {"bars": [[20, 24]]},
     "kick": {"rootMidi": 40, "pitchSt": 24, "tau": 0.03, "dec": 0.32, "bars": [[4, 22]], "four": [[8, 12], [16, 21]]},
     "bass": {"bars": [[4, 23]], "triMix": 0.3, "lp": 380},
     "levels": {"strings": 0.55, "piano": 0.45, "pverb": 0.7, "drone": 0.3, "pedal": 0.1, "ost1": 0.22, "ost2": 0.18, "atmos": 0.3, "bass": 0.3, "kick": 0.5},
     "master": {"targetLufs": -17.0, "tpCeil": -1.5, "sideHp": 140, "fadeInSec": 0.15, "fadeOutSec": 2.5}}
json.dump(R, open(sys.argv[1] if len(sys.argv) > 1 else "recipe.json", "w"), indent=1)
