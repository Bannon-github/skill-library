#!/usr/bin/env python3
"""Recipe for 2026-12-07 'Spruce Pulse' (E minor, Em-Cmaj7-G-D 2 bars each, 96 BPM, 32 bars).
Skills: MprrU3QmnuA (track-fitting blur pad from the track's own arp), kI4m5UBaeC8 (cinematic pulse bed),
8KqTkXQRnbs (scene ambience bed: boreal conifer forest by a lake at dusk, cool autumn)."""
import json, sys
# name, root midi (oct 3), arp chord tones (full), thinned voicing root/5th/top, bass root (oct 2)
CH = [("Em", 52, [52, 55, 59, 62], [52, 59, 67]), ("Cmaj7", 48, [48, 52, 55, 59], [48, 55, 64]),
      ("G", 55, [55, 59, 62, 66], [55, 62, 71]), ("D", 50, [50, 54, 57, 61], [50, 57, 66])]
BASS = {"Em": 40, "Cmaj7": 36, "G": 43, "D": 38}
chords = []
for b in range(32):
    n, r, tones, thin = CH[(b // 2) % 4]
    chords.append({"bar": b, "name": n, "root": r, "tones": tones, "thin": thin, "bass": BASS[n]})
R = {"name": "Spruce Pulse", "seed": 1207, "bpm": 96, "bars": 32, "tailSec": 3.0, "category": "pad", "key": "E minor (Em-Cmaj7-G-D, i-VI-III-VII, 2 bars each)", "drumsIn": 4,
     "chords": chords,
     # kI4: scale by intensity -> subtle (bass elements only) / full / light (bass removed) / full / outro
     "sections": [{"n": "intro pad", "b": [0, 4]}, {"n": "A subtle", "b": [4, 12]}, {"n": "B full", "b": [12, 20]},
                  {"n": "C light", "b": [20, 24]}, {"n": "D full", "b": [24, 30]}, {"n": "outro", "b": [30, 32]}],
     "arp": {"pattern": [0, 1, 2, 3, 2, 1, 2, 3], "oct": 12, "atk": 0.006, "dec": 0.32, "lp": 3800, "envOct": 1.3, "delayBeats": 1.0, "delayFb": 0.28, "delayMix": 0.22,
             "verbRt": 2.5, "bars": [[12, 20], [24, 30]]},
     "blur": {"downSt": -12, "passes": 2.5, "impSec": 1.3, "hp": 140, "lp": 7500, "dips": [[2000, -4, 2.5], [3000, -4, 2.5]], "seamMs": 40, "verbRt": 3.0},
     "pulse": {"atk": 0.004, "dec": 0.11, "sineOct": 12, "sawDetune": 0.18, "sawVoices": 5, "sawDec": 0.16, "sawLp": [600, 2400], "sawHp": 150, "envOct": 1.0,
               "bars": [[12, 20], [24, 30]], "sawBars": [[12, 20], [24, 30]], "lightBars": [[20, 24]]},
     "lowloop": {"hits": [[0, 1.0], [0.75, 0.5], [2, 0.8], [2.75, 0.45]], "f0": 70, "lp": 2500, "sat": 2.0, "bars": [[4, 20], [24, 30]]},
     "perc": {"hits": [[1, 0.7], [3, 0.6], [3.5, 0.5]], "f0": 260, "bpLo": 500, "bpHi": 1400, "lp": 3200, "dlyBeats": 0.75, "dlyFb": 0.3, "dlyMix": 0.3, "pan": 0.3, "bars": [[12, 20], [24, 30]]},
     "wt": {"harm": 14, "phraseBars": 8, "lp": 4500, "hp": 220, "bars": [[12, 30]]},
     "kick": {"hits": [0, 2.5], "f0": 48, "sweep": 2.5, "dec": 0.42, "dip": [300, -5], "bars": [[4, 20], [24, 30]]},
     "sub": {"bars": [[4, 20], [24, 30]], "duck": 0.4},
     "amb": {"in": 4, "out": 31.5, "wind": 0.9, "grass": 0.35, "insect": 0.12, "roar": 0.8, "leaves": 0.25, "callBar": 21, "callNotes": [76, 71], "climate": 0.08},
     "levels": {"blur": 0.62, "arp": 0.22, "pulse": 0.16, "saw": 0.13, "sub": 0.2, "lowloop": 0.17, "perc": 0.12, "wt": 0.12, "kick": 0.36, "amb": 0.22},
     "master": {"targetLufs": -17.0, "tpCeil": -1.5, "sideHp": 200, "fadeInSec": 0.05, "fadeOutSec": 2.5, "air": {"gain": 0.8, "hz": 3000, "lp": 14000}}}
json.dump(R, open(sys.argv[1] if len(sys.argv) > 1 else "recipe.json", "w"), indent=1)
