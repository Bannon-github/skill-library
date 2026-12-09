#!/usr/bin/env python3
"""Recipe for 2026-12-09 'Amber Crossing' (F Lydian -> F minor, 80 BPM, ritardando to 60 BPM into the outro).
Skills: ndG-6-vONNc (realistic noise-FM kick: near-field + far-field), fOZvAyiQgd4 (trailer drum mix: shortened decay, mic blend, stage spread, dynamic EQ),
5e0zB8jhYxw (mood transition: staggered overlap, swell mask, motif restated in minor, ritardando, held pedal note)."""
import json, sys
# chords: L = Lydian chord tones (pad voicing, B natural = #4), m = minor
LYD = {"F": [53, 60, 69, 71], "G": [55, 59, 62, 71]}      # F Lydian: F C A B ; G: G B D B
MIN = {"Fm": [53, 60, 68, 72], "Db": [49, 56, 61, 68]}    # Fm: F C Ab C ; Db: Db Ab Db Ab
R = {"name": "Amber Crossing", "seed": 1209, "bpm": 80, "bars": 26, "tailSec": 4.0, "category": "pad",
     "key": "F Lydian (F-G) -> F minor (Fm-Db), same tonic F", "drumsIn": 3,
     "rit": {"startBar": 20, "endBar": 23, "endBpm": 60},
     # harmony per 2 bars
     "harm": [[0, 2, "F", "L"], [2, 4, "G", "L"], [4, 6, "F", "L"], [6, 8, "G", "L"], [8, 10, "F", "L"], [10, 12, "G", "L"], [12, 14, "F", "L"],
              [14, 16, "Fm", "m"], [16, 18, "Db", "m"], [18, 20, "Fm", "m"], [20, 22, "Db", "m"], [22, 26, "Fm", "m"]],
     "sections": [{"n": "intro pad", "b": [0, 3]}, {"n": "mood A Lydian", "b": [3, 11]}, {"n": "transition", "b": [11, 16]},
                  {"n": "mood B minor", "b": [16, 22]}, {"n": "outro", "b": [22, 26]}],
     # ---- 5e0z layers (bar positions, fractional ok)
     "padA": {"tones": LYD, "in": [0, 0], "out": [13.0, 14.5], "voices": 3, "detune": 0.06, "centreMix": 0.6, "lp": 3600, "hp": 120,
              "verbRt": 5.0, "verbMix": 0.45, "openBars": 2.0, "overlapSec": 1.6},
     "strings": {"notes": [77, 84], "in": [11.0, 12.0], "out": [22.5, 24.5], "lp": 3200, "verbRt": 4.5, "verbMix": 0.5},
     "pedal": {"note": 41, "in": [12.0, 13.0], "out": [26.3, 27.3], "lp": 700},
     "padB": {"tones": MIN, "in": [13.5, 15.0], "out": [26.3, 27.3], "voices": 3, "detune": 0.06, "centreMix": 0.6, "lp": 2600, "hp": 120,
              "verbRt": 5.5, "verbMix": 0.5, "overlapSec": 1.6},
     "swell": {"start": 11.5, "peak": 13.6, "end": 15.6, "notes": [65, 72], "noiseBand": [1200, 5000], "noiseMix": 0.25, "verbRt": 5.0, "verbMix": 0.5},
     "motifLyd": {"notes": [[0, 72, 1.0], [1.5, 71, 0.5], [2, 69, 1.0], [4, 67, 1.5], [6, 65, 2.0]], "starts": [5, 9]},
     "motifMin": {"notes": [[0, 72, 1.0], [1.5, 70, 0.5], [2, 68, 1.0], [4, 67, 1.5], [6, 65, 2.0]], "starts": [13.5, 18]},
     "motif": {"atk": 0.04, "dec": 0.7, "lp": 3000, "verbRt": 3.5, "verbMix": 0.35},
     # ---- ndG realistic kick
     "kick": {"near": {"len": 0.45, "fStart": 150, "fEnd": 50, "pdec": 0.03, "nzLp": 4000, "fmHoldMs": 1.0, "fmDecMs": 6.0, "fmHz": 300, "adec": 0.12, "atkMs": 1.5,
                       "eq": {"midF": 600, "midDb": -4, "midQ": 0.9, "bassF": 110, "bassDb": 3, "hiF": 2500, "hiDb": 3, "resoF": 70, "resoDb": 6, "resoQ": 5}},
              "far": {"len": 0.8, "f": 150, "nzLp": 3500, "fmHoldMs": 3, "fmDecMs": 40, "fmHz": 220, "adec": 0.25, "atkMs": 3,
                      "eq": {"bassF": 180, "bassDb": 4, "subHp": 60, "hiF": 3000, "hiDb": 2.5}},
              "farDelayMs": 10, "haasMs": 16, "farLevelDb": -14, "farSideHp": 220, "lp": 6000,
              "patA": [[0, 1.0], [2.5, 0.8]], "patB": [[0, 0.9]], "barsA": [[3, 15]], "barsB": [[15, 22]]},
     # ---- fOZv trailer drums (low ensemble toms)
     "toms": {"rawDecaySec": 7.0, "decaySec": 2.5,
              "drums": [{"n": "low", "f0": 65, "pan": -0.45, "lfe": 0.35, "hits": [[0, 0.0, 1.0], [2, 2.0, 0.8]], "period": 4, "barsA": [[3, 15]], "barsB": [[15, 22]]},
                        {"n": "mid", "f0": 87, "pan": 0.5, "lfe": 0.12, "hits": [[1, 2.0, 0.85], [3, 0.0, 0.75]], "period": 4, "barsA": [[3, 15]], "barsB": [[16, 22]]}],
              "mics": {"close": 1.0, "room": 0.35, "hall": 0.5, "lfe": 0.3},
              "roomRt": 1.1, "hallRt": 4.5, "lfeLp": 90, "moodB": {"hallMul": 1.4, "closeMul": 0.8},
              "dynEq": {"f": 1800, "q": 3.0, "defaultDb": 1.5, "loudDb": 3.5, "threshDb": -26}},
     "levels": {"padA": 0.5, "strings": 0.2, "pedal": 0.14, "padB": 0.45, "swell": 0.2, "motifLyd": 0.16, "motifMin": 0.16, "kick": 0.36, "toms": 0.3},
     "master": {"targetLufs": -17.0, "tpCeil": -1.5, "sideHp": 200, "fadeInSec": 0.08, "fadeOutSec": 3.0, "air": {"gain": 1.0, "hz": 5000, "lp": 10000}}}
json.dump(R, open(sys.argv[1] if len(sys.argv) > 1 else "recipe.json", "w"), indent=1)
