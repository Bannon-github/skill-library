#!/usr/bin/env python3
"""Recipe for 2026-12-08 'Break Lantern' (G minor, Gm-F-Dm-F 2 bars each, 80 BPM half-time ambient breakbeat feel, 26 bars).
Skills: g11aNq3C7gg (ambient breakbeat drum bed), FA2iwomjy8M (two-layer bass, sub-first), UC2hLWImUEA (phaser on the reverb return)."""
import json, sys
# chords (source g11: Gm F Dm F). tones = pad voicing with middle notes +1 oct; root = lowest chord note
CH = [("Gm", [55, 70, 74], 43), ("F", [53, 69, 72], 41), ("Dm", [50, 69, 74], 38), ("F", [53, 69, 72], 41)]
chords = []
for b in range(26):
    n, tones, root = CH[(b // 2) % 4]
    chords.append({"bar": b, "name": n, "tones": tones, "root": root})
R = {"name": "Break Lantern", "seed": 1208, "bpm": 80, "bars": 26, "tailSec": 4.0, "category": "pad",
     "key": "G minor (Gm-F-Dm-F, i-VII-v-VII, 2 bars each)", "drumsIn": 3,
     "chords": chords,
     # g11 s7 arrangement, rescaled; hook = bass + saturated drums together (bar 4, 12.0 s)
     "sections": [{"n": "intro pad", "b": [0, 3]}, {"n": "hook 1", "b": [3, 12]}, {"n": "bridge", "b": [12, 16]},
                  {"n": "hook 2", "b": [16, 22]}, {"n": "outro", "b": [22, 26]}],
     # ---- g11 ambient breakbeat drum bed
     "pad": {"voices": 3, "detune": 0.07, "lp": 2600, "hp": 110, "verbRt": 5.0, "verbMix": 0.45, "openBars": 2.0, "overlapSec": 1.6, "centreMix": 0.6,
             "shim": {"detune": 0.22, "voices": 5, "lp": 5000, "hp": 500, "bars": [[16, 22]]}},
     "spine": {"kick": [[0, 1.0], [2.5, 0.8]], "kickF0": 47, "kickSweep": 2.2, "kickDec": 0.38, "kickDip": [280, -4], "kickAtkMs": 6, "kickClick": 0.0,
               "snare": [[1, 1.0], [3, 1.0]], "snareA": {"tone": 190, "noise": [400, 2400], "dec": 0.16},
               "snareB": {"tone": 215, "noise": [500, 2800], "dec": 0.2}, "snareAtkMs": 8, "snareNoiseAtkMs": 40, "snareLp": 3000, "snareSmoothMs": 0.12,
               "bars": [[3, 22]]},
     "top": {"hp": 600, "loopA": [[0, "t", 0.35], [0.75, "g", 0.25], [1.25, "t", 0.3], [1.5, "g", 0.3], [2, "t", 0.35], [2.75, "g", 0.25], [3.25, "t", 0.3], [3.5, "g", 0.3], [4.5, "g", 0.25], [5, "t", 0.35], [5.75, "g", 0.3], [6, "t", 0.3], [6.75, "g", 0.25], [7.25, "t", 0.3], [7.5, "g", 0.3]],
             "loopB": [[0.5, "g", 0.3], [1, "t", 0.35], [1.75, "g", 0.3], [2.5, "g", 0.3], [3, "t", 0.35], [3.75, "g", 0.3], [4.25, "t", 0.3], [5.5, "g", 0.3], [6.5, "t", 0.35], [7, "g", 0.3]],
             "swapEveryBars": 4, "swapBeats": 2, "atkMs": 28, "lp": 3800, "hpOrder": 6, "bars": [[3, 22]]},
     "sat": {"drive": 1.6, "hiHp": 2500, "hiDrive": 1.5, "hiMix": 0.15},
     "melody": {"call": [[0, 74, 1.0], [1.5, 72, 0.5], [2, 70, 1.5], [5, 67, 1.0], [6.5, 69, 1.5]],
                "resp": [[3.5, 79, 0.5], [4, 77, 1.0], [7.5, 82, 0.5]],
                "callBars": [[8, 12], [16, 22]], "respBars": [[8, 12], [16, 22]],
                "bridge": {"notes": [[0, 70, 2.0], [2, 74, 2.0], [4, 72, 2.0], [6, 69, 2.0], [8, 70, 2.0], [10, 74, 2.0], [12, 77, 4.0]], "bars": [[12, 16]]}},
     # ---- FA2 two-layer bass
     "bass": {"rhythm": [[0, 1.5], [2, 0.5], [2.5, 1.5]], "sub": {"f0": [40, 60], "closedHz": 60, "envHz": 320, "fdec": 0.09, "adec": 0.22, "atkMs": 6, "sus": 0.35, "sdec": 0.6},
              "high": {"oct": 12, "voices": 3, "detune": 0.12, "closedHz": 160, "envHz": 1100, "fdec": 0.07, "adec": 0.13, "atkMs": 8, "sus": 0.2, "hp": 130, "hpOrder": 4, "hpPasses": 2, "sdec": 0.5},
              "bars": [[3, 22]], "bridgeSubOnly": [[12, 16]], "duck": 0.35},
     # ---- UC2 phaser on reverb return (send from snare + call/response melody)
     "ret": {"predelay": 0.15, "rt": 5.0, "diffusion": 0.8, "send": 0.5, "return": 0.5,
             "phaser": {"rate": 0.2, "depth": 0.6, "fb": 0.5, "stages": 6, "mix": 0.5, "spread": 0.75},
             "sendParts": {"snare": 1.0, "melody": 1.0}},
     "levels": {"pad": 0.5, "shim": 0.22, "kick": 0.34, "snare": 0.2, "top": 0.09, "call": 0.16, "resp": 0.1, "bridge": 0.16,
                "sub": 0.26, "high": 0.16, "ret": 0.12},
     "master": {"targetLufs": -17.0, "tpCeil": -1.5, "sideHp": 200, "fadeInSec": 0.08, "fadeOutSec": 3.0, "air": {"gain": 0.9, "hz": 5000, "lp": 13000}}}
json.dump(R, open(sys.argv[1] if len(sys.argv) > 1 else "recipe.json", "w"), indent=1)
