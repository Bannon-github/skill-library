#!/usr/bin/env python3
"""Recipe for 2026-12-13 (D minor, 92 BPM, 4/4, 28 bars).
Skills: rK0pEiBYfq8 evolving modal-synthesis pad (friction exciter -> modal bank, pinned-partial warp, partial-limited bed,
serial comb -> master LP, key-tracked brilliance, washed shimmer/reverb); GcZILAUGEyU stereo delay motion (ping-pong
quarter bounce, band-limited repeats, dual-parallel dotted-8th/quarter with cross-feedback in the B section, send automation);
vLwPvaG1_xo trailer percussion role stack (dry low driver lows cut/highs up, panned woody pair, big hits every other downbeat
with pre-swell, deep distorted cymbal swells, 12-beat riser; toppers skipped = ticking)."""
import json
V = {"Dm": [50, 57, 62, 65], "Bb": [46, 58, 62, 65], "F": [48, 57, 60, 65], "C": [48, 55, 60, 64]}
ROOT = {"Dm": 38, "Bb": 34, "F": 41, "C": 36}
MOT = {"Dm": [[0, 69, 2], [2, 65, 1], [3, 74, 3], [6, 69, 2]], "Bb": [[0, 74, 2], [2, 70, 1], [3, 65, 3], [6, 70, 2]],
       "F": [[0, 72, 2], [2, 69, 1], [3, 77, 3], [6, 72, 2]], "C": [[0, 76, 2], [2, 72, 1], [3, 67, 3], [6, 72, 2]]}
PROG = ["Dm", "Bb", "F", "C"]
harm = [[2 * i, 2 * i + 2, PROG[i % 4]] for i in range(13)] + [[26, 28, "Dm"]]
R = {
 "name": "Iron Lantern", "seed": 1213, "bpm": 92, "beats": 4, "bars": 28, "tailSec": 5.0, "category": "pad", "drumsIn": 4,
 "key": "D minor, i-VI-III-VII (Dm Bb F C), 2 bars per chord, 4/4", "voicing": V, "roots": ROOT, "motif": MOT, "harm": harm,
 "sections": [{"n": "intro (modal pad alone)", "b": [0, 4]}, {"n": "A (driver, woody pair, big hits, melody + ping-pong)", "b": [4, 12]},
              {"n": "B (dual-parallel delay, riser bars 17-20)", "b": [12, 20]}, {"n": "C (full stack)", "b": [20, 26]}, {"n": "outro (pad + delay throws)", "b": [26, 28]}],
 "modal": {"partials": 22, "topHz": 10000, "pin": 2, "ringBwHz": 0.8, "warpDepth": 0.01, "warpRate": 0.06, "voiceRateOffset": 0.007, "detuneCentsR": 4.0,
           "frictionLp": 9000, "frictionColor": "white", "collision": 0.25, "brightBase": 0.6, "brightPerSemi": 0.03, "levelPerOct": 0.5, "atk": 1.6, "rel": 1.4},
 "bed": {"kStart": 2, "kEnd": 14, "openSec": 4.0, "level": 0.45},
 "comb": {"hz": 146.83, "fb": 0.7, "mix": 0.25}, "masterLp": 12000, "padHp": 100, "padMidCut": [300, -5.0, 0.8],
 "shimmer": {"semis": 12, "delay": 0.09, "fb": 0.35, "hp": 400, "lp": 10000, "win": 0.08, "mix": 0.25}, "padVerb": {"rt": 5.0, "mix": 0.45},
 "melody": {"bars": [6, 26], "atk": 0.025, "ringBwHz": 1.0, "rolloff": 1.1, "partials": 6, "topHz": 4500, "pan": 0.0},
 "delay": {"pp": {"tl": 0.652, "tr": 0.652, "fbBounce": 1.0, "fbReturn": 0.45, "hp": 100, "lp": 3000, "sat": 0.1, "mod": 0.0, "bars": [[4, 12], [20, 28]]},
           "dual": {"tl": 0.489, "tr": 0.652, "fb_ll": 0.45, "fb_rr": 0.30, "fb_rl": 0.12, "fb_lr": 0.08, "hp": 100, "lp": 3000, "sat": 0.1, "mod": 0.0, "bars": [[12, 20]]},
           "sendBase": 0.2, "sendThrow": 0.45, "throwBars": [[11.5, 12], [19.5, 20], [26, 28]]},
 "drums": {"bars": [4, 26],
   "driver": {"beats": [0, 1.5, 2, 3], "vel": [1.0, 0.6, 0.8, 0.7], "f0": 110, "fEnd": 73.4, "drop": 0.05, "dec": 0.3, "atkMs": 9, "noiseBp": [200, 2000], "noiseDec": 0.035,
              "hp": 50, "lowShelfDb": -6, "hiShelfHz": 2000, "hiShelfDb": 3, "drumLp": 3500},
   "woodL": {"beats": [1, 3], "hz": 900, "pan": -0.5, "dec": 0.07, "atkMs": 9}, "woodR": {"beats": [2.5], "beatsB": [2.5, 3.5], "hz": 1400, "pan": 0.5, "dec": 0.06, "atkMs": 9},
   "bigHit": {"every": 2, "f0": 70, "fEnd": 41.2, "dec": 0.9, "preSwell": 0.35}, "verbRt": 1.2, "verbMix": 0.06},
 "swells": {"endBars": [12, 20, 26], "lenSec": 2.6, "lpStart": 300, "lpEnd": 3500, "drive": 3.0},
 "riser": {"startBar": 17, "beats": 12, "bpStart": 500, "bpEnd": 5000, "hp": 400, "hiShelfDb": 6},
 "bass": {"bars": [4, 26], "lp": 260, "sawLevel": 0.3, "atk": 0.08},
 "levels": {"pad": 0.55, "melody": 0.7, "delay": 2.0, "driver": 0.3, "wood": 0.07, "bigHit": 0.2, "swell": 0.1, "riser": 0.08, "bass": 0.08},
 "master": {"targetLufs": -17.0, "tpCeil": -1.5, "sideHp": 150, "verbRt": 3.0, "verbMix": 0.05, "fadeInSec": 0.05, "fadeOutSec": 5.0, "airHz": 3000, "airDb": 6.5, "drive": 1.2}
}
json.dump(R, open("recipe.json", "w"), indent=1); print("recipe ok")
