#!/usr/bin/env python3
"""Recipe for 2026-12-14 (E minor, 84 BPM, 4/4, 28 bars).
Skills: UShjYsGgWcM three-layer complementary pad (dark LP+drive morph layer with LFO-only cutoff, bright 24 dB BP layer with long
filter env + own amp env, ~6% LFO'd 12 dB BP noise layer, ~90% wet big reverb, degradation AFTER the reverb (tape sat, second
saturator, top-end crush grit, ~3 kHz BP-noise erosion), subtle multiband upward expander last; wow/flutter + pitch drift skipped);
cVdEtw225rA cascading parallel doublers on the mono lead (40/80/120 ms at -2/-5/-10 dB, 100% wet, trim to dry level,
optional low chorus chain, mod 1-3 Hz low amount); 8eAQ0VdW0Cw soft/felt kick (sine body, moderate pitch env 40-80 ms drop,
2-5 ms amp attack, short decay, separate BP-noise attack layer + tiny pitch-dropped saw, gentle drive)."""
import json
V = {"Em": [52, 59, 64, 67], "C": [48, 55, 60, 64], "G": [47, 55, 62, 67], "D": [50, 57, 62, 66]}
ROOT = {"Em": 28, "C": 36, "G": 31, "D": 38}
MOT = {"Em": [[0, 71, 3], [3, 67, 1], [4, 76, 3], [7, 74, 1]], "C": [[0, 72, 3], [3, 67, 1], [4, 76, 2], [6, 79, 2]],
       "G": [[0, 74, 3], [3, 71, 1], [4, 79, 3], [7, 78, 1]], "D": [[0, 78, 3], [3, 74, 1], [4, 69, 2], [6, 74, 2]]}
PROG = ["Em", "C", "G", "D"]
harm = [[2 * i, 2 * i + 2, PROG[i % 4]] for i in range(13)] + [[26, 28, "Em"]]
R = {
 "name": "Tape Doubles", "seed": 1214, "bpm": 84, "beats": 4, "bars": 28, "tailSec": 5.0, "category": "pad", "drumsIn": 4,
 "key": "E minor, i-VI-III-VII (Em C G D), 2 bars per chord, 4/4", "voicing": V, "roots": ROOT, "motif": MOT, "harm": harm,
 "sections": [{"n": "intro (three-layer pad alone)", "b": [0, 4]}, {"n": "A (felt kick + snare + sub, doubled lead from bar 6)", "b": [4, 12]},
              {"n": "B (lead + chorus chain, kick ghost)", "b": [12, 20]}, {"n": "C (full)", "b": [20, 26]}, {"n": "outro (pad + doubler tails)", "b": [26, 28]}],
 "pad": {
   "L1": {"detuneC": 3.0, "lfo1Hz": 0.07, "lfo3Hz": 0.045, "cutLo": 700, "cutHi": 2200, "res": 0.35, "drive": 2.0, "atk": 2.5, "rel": 2.5, "level": 1.0},
   "L2": {"lfo2Hz": 0.11, "bpLo": 1500, "bpHi": 4200, "q": 3.0, "fAtk": 3.0, "fDec": 4.0, "atk": 1.2, "rel": 3.5, "lfoAmt": 0.15, "level": 0.75, "octUp": 12},
   "L3": {"level": 0.06, "bpLo": 3500, "bpHi": 9000, "q": 1.5, "lfoHz": 0.05, "volLfo": 0.15},
   "verbRt": 6.5, "verbDamp": 13000, "verbSize": 2.2, "wet": 0.9, "dry": 0.1, "hp": 90, "xmix": 0.3, "introAtk": 4.0, "introShape": 1.0, "sideHp": 220, "sideGain": 0.75, "lowMidBoost": [140, 4.0, 0.9],
   "tapeDrive": 1.6, "sat2": 1.3, "crushBits": 8, "crushHp": 6000, "crushMix": 0.04, "erosionHz": 3000, "erosionAmt": 0.03,
   "expDepth": 0.3, "expMaxDb": 4.0, "expBands": [250, 2500]},
 "lead": {"bars": [6, 26], "atk": 0.12, "rel": 0.35, "lp": 3200, "pw": 0.35, "detuneSub": 0.0},
 "doubler": {"ms": [40, 80, 120], "db": [-2, -5, -10], "spreadMs": 6.0, "rateHz": [1.5, 1.7, 1.9], "depthMs": [0.08, 0.05, 0.03],
             "chorus": {"bars": [[12, 26]], "db": -14, "rate": 0.6, "depthMs": 0.1, "baseMs": 18}, "trimToDry": True},
 "drums": {"bars": [4, 26],
   "kick": {"beats": [0, 2], "ghostB": [2.5], "vel": [1.0, 0.85], "ghostVel": 0.45, "f0": 120, "fEnd": 41.2, "drop": 0.06, "atkMs": 4.0, "dec": 0.32,
            "noiseBp": 1200, "noiseQ": 1.2, "noiseDec": 0.015, "noiseLvl": 0.18, "sawLvl": 0.06, "sawF0": 1800, "sawDrop": 0.004, "sawDec": 0.008, "drive": 1.4, "lp": 3000},
   "snare": {"beats": [1, 3], "tone": 185, "toneDec": 0.09, "nzLo": 900, "nzHi": 4500, "nzDec": 0.11, "atkMs": 8.0, "lvl": 0.35, "lp": 3500},
   "verbRt": 1.4, "verbMix": 0.12},
 "bass": {"bars": [4, 26], "lp": 220, "atk": 0.08, "h2": 0.4},
 "levels": {"pad": 0.6, "lead": 0.28, "kick": 0.5, "snare": 0.12, "bass": 0.15},
 "master": {"targetLufs": -17.0, "tpCeil": -1.5, "sideHp": 150, "verbRt": 2.5, "verbMix": 0.04, "fadeInSec": 0.05, "fadeOutSec": 5.0, "airHz": 6000, "airDb": 7.5, "drive": 1.2}
}
json.dump(R, open("recipe.json", "w"), indent=1); print("recipe ok")
