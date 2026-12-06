#!/usr/bin/env python3
"""Recipe for 2026-12-06 'Pipe Bloom' (D minor, Dm-Bb-F-C 1 bar each, 84 BPM, 28 bars).
Skills: CW3jk3BgE1E (ambient variation sets + presence/focus map + frequency-slot plan), lzRl8gfa-M8 (shimmer reverb: +12 st pitch-shift
in a feedback delay into a long lush reverb), VP3OmHcvMew (industrial cinematic drums: 3 hits, -24 st, key-tuned boom, 3-band distortion, pipe resonator, bus chain)."""
import json, sys
CH = [("Dm", 50, [50, 53, 57]), ("Bb", 46, [46, 50, 53]), ("F", 53, [53, 57, 60]), ("C", 48, [48, 52, 55])]
BASS = {"Dm": 38, "Bb": 34, "F": 41, "C": 36}
chords = []
for b in range(28):
    n, r, tri = CH[b % 4]
    third, fifth = tri[1], tri[2]
    chords.append({"bar": b, "name": n, "root": r, "seq3": [r, fifth, r + 12],                       # CW: osc1 3-step sequence
                   "seq4": [third + 12, fifth + 12, r + 24, fifth + 12], "bass": BASS[n]})          # CW: osc2 4-step sequence (polymetric)
R = {"name": "Pipe Bloom", "seed": 1206, "bpm": 84, "bars": 28, "tailSec": 3.0, "category": "pad", "key": "D minor (Dm-Bb-F-C, i-VI-III-VII)", "drumsIn": 4,
     "chords": chords,
     "sections": [{"n": "intro pad", "b": [0, 4]}, {"n": "A pad focus", "b": [4, 12]}, {"n": "B melody focus", "b": [12, 20]}, {"n": "C all up", "b": [20, 24]}, {"n": "outro", "b": [24, 28]}],
     # CW focus map -> which variation each voice plays per section (crossfaded over ~1 beat)
     "focus": {"pad": [[0, 4, "low"], [4, 12, "mid"], [12, 20, "high"], [20, 24, "mid"], [24, 28, "low"]],
               "tex": [[4, 12, "back"], [12, 20, "bright"], [20, 24, "back"], [24, 28, "deep"]],
               "mel": [[12, 24, "front"], [24, 26, "back"]]},
     "pad": {"stepBeats": 1.0, "atk": 0.09, "rel": 0.35, "envDec": 0.6, "envOct": 1.2, "q": 0.9, "shapeRandBars": 2, "fmRatio": 2.0, "fmIdx": 0.6, "fmLfoHz": 0.11, "fmLfoDepth": 0.5,
             "var": {"low": {"hp": 90, "lp": 2200, "drive": 2.0, "gain": 1.0}, "mid": {"hp": 220, "lp": 6000, "drive": 1.0, "gain": 1.0}, "high": {"hp": 650, "lp": 9000, "drive": 1.0, "gain": 0.75}}},
     "tex": {"loopSec": 3.2, "xfade": 0.4, "var": {"deep": {"bp": 380, "q": 1.2, "mod": 0.5, "gain": 0.8}, "back": {"bp": 1500, "q": 0.9, "mod": 0.2, "gain": 0.7}, "bright": {"bp": 6500, "q": 0.6, "hp": 2500, "mod": 0.15, "gain": 1.0}}},
     "mel": {"loop": [[0, 69, 2], [2, 72, 1], [3, 74, 1], [4, 77, 2], [6, 74, 1], [7, 70, 1], [8, 69, 2], [10, 72, 1], [11, 77, 1], [12, 76, 3], [15, 67, 1]],
             "atk": 0.03, "dec": 0.9, "hp": 300, "lp": 4500, "spreadLfoHz": 0.07, "shapeLfoHz": 0.05, "var": {"front": 1.0, "back": 0.45}},
     "shimmer": {"semis": 12, "delayL": 0.42, "delayR": 0.49, "sendRampSec": 4.0, "fb": 0.45, "hp": 280, "lp": 6500, "win": 0.08, "rt": 7.0, "size": 2.4, "damp": 9500, "wetHp": 300, "dryIn": 0.6, "shIn": 0.8},
     "drums": {"bars": [4, 26], "rootMidi": 26,
               "kick": {"hits": [[0, 1.0], [1.5, 0.72], [3.25, 0.55]], "sweepSt": 36, "tau": 0.03, "boomDec": 0.62, "drive": 2.5, "damp": 2000,
                        "split": [136, 746, 2230], "midShape": 0.77, "midBias": -0.86, "hiFold": 0.21, "eq200": 3.0, "hp": 30, "lp": 7000, "glueThr": -4.3, "makeup": 3.2},
               "snare": {"hits": [[2, 0.9]], "pitchSt": -24, "tones": [180, 330], "noiseHp": 1000, "res": {"model": "pipe", "midi": 50, "fb": 0.82, "mix": 0.25},
                         "midShape": 0.76, "lp": 3500, "verb": {"rt": 1.5, "bp": [300, 3000], "wet": 0.39}, "hp": 60, "makeup": 3.65},
               "hand": {"hits": [[1, 0.6], [3, 0.5], [3.5, 0.75]], "pitchSt": -24, "f0": 380, "db": -19.7, "glueThr": -5.9},
               "bus": {"verbRt": 12.8, "verbWet": 0.071, "verbDamp": 3500, "lowSoftDb": 5.3, "hiSoft": 0.36, "parThr": -42.4, "parRatio": 6, "parMix": 0.31}},
     "bass": {"bars": [[4, 26]], "triMix": 0.25, "lp": 300, "duck": 0.35},
     "levels": {"pad": 0.55, "tex": 0.2, "mel": 0.26, "shim": 0.30, "drums": 0.5, "bass": 0.24},
     "master": {"targetLufs": -17.0, "tpCeil": -1.5, "sideHp": 120, "fadeInSec": 0.05, "fadeOutSec": 2.5, "air": {"gain": 1.0, "hz": 3000, "lp": 14000}}}
json.dump(R, open(sys.argv[1] if len(sys.argv) > 1 else "recipe.json", "w"), indent=1)
