#!/usr/bin/env python3
"""Recipe for 2026-12-11 'Gap Answer' (D minor, 80 BPM, 23 bars).
Skills: oxJBrhyQ5jk 16-bar block story with bass call and response (newest hunt, 2026-12-11),
Z6IUhXyOvFc clear-bass workflow / three bass-line roles, pYHFKgJSkeQ section-switched pad mix."""
import json
# pad chord tones (MIDI), bass roots (MIDI) chosen so the fundamental lands 40-80 Hz
PAD = {"Dm": [50, 53, 57, 62, 65], "Bb": [46, 50, 53, 58, 62], "F": [53, 57, 60, 65, 69], "C": [48, 52, 55, 60, 64]}
ROOT = {"Dm": 38, "Bb": 34, "F": 29, "C": 36}   # D2 73.4, Bb1 58.3, F2 87.3, C2 65.4
R = {
 "name": "Gap Answer", "seed": 1211, "bpm": 80, "bars": 23, "tailSec": 4.0, "category": "pad",
 "key": "D minor (Dm-Bb-F-C, 2 bars each)", "drumsIn": 3,
 "harm": [[0, 3, "Dm"], [3, 5, "Dm"], [5, 7, "Bb"], [7, 9, "F"], [9, 11, "C"], [11, 13, "Dm"],
           [13, 15, "Bb"], [15, 17, "F"], [17, 19, "C"], [19, 21, "Dm"], [21, 23, "Dm"]],
 "sections": [
   {"n": "intro (pad only)", "b": [0, 3]},
   {"n": "block bars 1-4: cell 1", "b": [3, 7]},
   {"n": "block bars 5-8: cell 2 + Reese close", "b": [3 + 4, 3 + 8]},
   {"n": "block bars 9-12: cell 3", "b": [11, 15]},
   {"n": "block bars 13-16: cell 4 + Reese close + riser", "b": [15, 19]},
   {"n": "outro (pad, bass and drums leave)", "b": [19, 23]}],
 "block": {"start": 3, "bars": 16},
 # block-relative bars (0..15)
 "story": {
   "mainPhrase": [0.0, 2.0],
   "answers": {"0": "gnarly1", "1": "noise", "2": "gnarly2", "3": "noise"},
   "answerPhrase": [2.0, 4.0],
   "reeseBars": [[6, 8], [14, 16]],
   "rideBars": [6, 8],
   "lastTwoBars": [14, 16],
   "riserBars": [14, 16]
 },
 "pad": {"tones": PAD, "voices": 3, "detune": 0.06, "lp": 3600, "hpA": 60, "hpB": 200, "highShelfDb": 1.5, "highShelfHz": 6000,
          "seatSplitMidi": 58, "seatPan": 0.45,
          "comp": {"ratio": 1.8, "attMs": 50, "relMs": 450, "grTargetDb": 2.0},
          "verbRt": 4.5, "verbMix": 0.32, "bodyDropDb": -2.0, "overlapSec": 1.6, "openBars": 2.0},
 "bass": {
   "roots": ROOT,
   "lowCutOthersHz": 120,
   "main": {"role": "sustained root per bar", "subLevel": 0.9, "sawLevel": 0.35, "sawLp": 700, "atk": 0.04, "rel": 0.18},
   "gnarly1": {"driveDb": 9.0, "lp": 900, "atk": 0.012, "rel": 0.12, "shape": "saw"},
   "gnarly2": {"driveDb": 7.0, "lp": 1500, "atk": 0.012, "rel": 0.12, "shape": "square", "fifth": 0.35},
   "noise": {"upperWidth": 0.3, "bpLo": 150, "bpHi": 600, "toneLevel": 0.8, "noiseLevel": 0.9, "lp": 2500, "atk": 0.02, "rel": 0.12},
   "reese": {"hpShape": "updown", "hpQ": 0.8, "sawHp": 30, "subOctaveDown": False, "upperWidth": 0.35, "unisonDetunePct": 0.10, "fineCents": 7.0, "driveDb": 9.0, "hpStart": 40, "hpEnd": 75, "topLp": 3200, "midDipHz": 500, "midDipDb": -2.0}
 },
 "drums": {
   "low": {"f0": 62, "drop": 0.3, "atkMs": 8, "dec": 0.38, "hits": [[0.0, 120], [2.5, 70]]},
   "woodL": {"bp": 850, "q": 2.5, "atkMs": 12, "dec": 0.09, "pan": -0.5, "hits": [[1.5, 80], [3.5, 72]]},
   "woodR": {"bp": 1500, "q": 3.0, "atkMs": 12, "dec": 0.07, "pan": 0.5, "hits": [[0.75, 64], [2.75, 70], [3.25, 58]]},
   "ride": {"partials": [1430, 2150, 2980], "atkMs": 160, "dec": 0.55, "hits": [[0.0, 84], [1.0, 60], [2.0, 76], [3.0, 60]], "lp": 4200},
   "verbRt": 2.4, "verbMix": 0.16
 },
 "riser": {"hp": 400, "lpStart": 1200, "lpEnd": 6500, "peakOverPadDb": 3.0},
 "melody": {"atk": 0.08, "dec": 1.2, "lp": 3000,
   "notes": [[7, 0, 74, 2], [7, 2, 77, 2], [8, 0, 76, 3], [9, 0, 72, 2], [9, 2, 74, 2],
             [11, 0, 74, 2], [11, 2, 77, 2], [12, 0, 76, 2], [12, 2, 74, 2], [13, 0, 70, 3], [14, 0, 72, 4]]},
 "levels": {"pad": 0.85, "bassMain": 0.17, "bassGnarly": 0.24, "bassNoise": 0.24, "bassReese": 0.28,
             "low": 0.3, "wood": 0.22, "ride": 0.16, "melody": 0.26, "riser": 0.16},
 "master": {"targetLufs": -17.0, "tpCeil": -1.5, "sideHp": 200, "fadeInSec": 0.08, "fadeOutSec": 3.5}
}
json.dump(R, open("recipe.json", "w"), indent=1)
print("recipe ok")
