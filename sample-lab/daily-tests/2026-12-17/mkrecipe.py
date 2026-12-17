#!/usr/bin/env python3
"""Recipe for 2026-12-17 (A minor, 96 BPM, 4/4, 32 bars = 80 s + tail).
Skills: B1J1yYjl0n0 visceral granular atmosphere (grain layers A inharmonic noise / B metallic, crosswise slow LFOs on density/length,
glue LP on A+B, unfiltered surface grain C, sub, diode saturation, multiband detail, band-limited hall);
_p4mh5yXGSQ kick punch (DIY transient shaper: per-kick drawn envelope -> high-shelf boost, after drive/compression);
tAHpU-qkAMU long-form ambient arrangement section map, compressed to 32 bars."""
import json
V = {"Am": [57, 60, 64, 69], "F": [57, 60, 65, 69], "C": [55, 60, 64, 67], "G": [55, 59, 62, 67]}
ROOT = {"Am": 33, "F": 29, "C": 36, "G": 31}
PROG = ["Am", "F", "C", "G"]
harm = [[2 * i, 2 * i + 2, PROG[i % 4]] for i in range(16)]
# steady theme motif (fixed pitches): [beat, midi, beats]
LEAD = {"Am": [[0, 76, 3], [3, 72, 1], [4, 74, 2], [6, 76, 2]], "F": [[0, 77, 3], [3, 76, 1], [4, 72, 4]],
        "C": [[0, 79, 3], [3, 76, 1], [4, 72, 2], [6, 74, 2]], "G": [[0, 74, 3], [3, 71, 1], [4, 67, 4]]}
R = {
 "name": "Granular Map", "seed": 1217, "bpm": 96, "beats": 4, "bars": 32, "tailSec": 4.5, "category": "pad", "drumsIn": 4,
 "key": "A minor, i-VI-III-VII (Am F C G), 2 bars per chord, 4/4", "voicing": V, "roots": ROOT, "leadNotes": LEAD, "harm": harm,
 "sections": [{"n": "intro + atmospherics (pad + granular atmos alone)", "b": [0, 4]}, {"n": "main 1 (drums in 10 s, pads, atmos)", "b": [4, 8]},
              {"n": "layer adds (bass in)", "b": [8, 12]}, {"n": "bass 24 bars... then mini breakdown/bridge", "b": [12, 16]},
              {"n": "strip-back (drums + light atmos)", "b": [16, 18]}, {"n": "theme change (shorter stepped-filter pads, keys)", "b": [18, 22]},
              {"n": "melodic build (bass back, lead sequence, keys)", "b": [22, 26]}, {"n": "32-bar breakdown compressed (melodic only)", "b": [26, 28]},
              {"n": "full main (everything melodic + drums)", "b": [28, 30]}, {"n": "outro (pads + atmos only)", "b": [30, 32]}],
 "pad": {"unisonC": [-6, 0, 6], "lp": 2200, "atk": 1.2, "rel": 1.8, "introAtk": 2.5, "verbRt": 4.0, "wet": 0.3, "sideHp": 200,
         "bars": [[0, 16], [18, 32]], "lvl": 0.30},
 "shortPad": {"bars": [18, 28], "stepBeats": 0.5, "lpLo": 700, "lpHi": 2600, "pattern": [0.0, 0.35, 0.15, 0.7, 0.3, 0.55, 0.2, 1.0],
              "atk": 0.6, "rel": 1.0, "lvl": 0.20},
 "keys": {"bars": [[18, 26], [28, 30]], "steps": [0, 2.5], "dur": 1.2, "atkMs": 25, "lp": 2800, "lvl": 0.13},
 "lead": {"bars": [[22, 26], [28, 30]], "atk": 0.3, "rel": 0.6, "lp": 3400, "delayLvl": 0.2, "lvl": 0.20, "inFadeBars": 1},
 "gran": {"A": {"base": 110.0, "ratios": [1.0, 1.47, 2.09, 2.76, 3.83, 5.12], "sizeMs": 140, "rate": 22, "lenMod": 0.3, "densMod": 0.35, "hp": 150},
          "B": {"base": 330.0, "ratios": [1.0, 2.71, 4.07, 5.43, 7.91], "sizeMs": 70, "rate": 30, "lenMod": 0.0, "densMod": 0.3, "hp": 400},
          "C": {"sizeMs": 170, "rate": 26, "bp": [2500, 7000]},
          "lfoHz": [0.07, 0.11, 0.05], "glueLp": [1400, 3200], "xfade": 0.35, "lvl": 0.16, "surfLvl": 0.025,
          "diodeDrive": 1.6, "mb": {"lowHz": 200, "highHz": 2500, "lowGr": 0.75, "midUp": 1.25, "hiUp": 1.35},
          "hallRt": 5.0, "hallWet": 0.35, "hallLp": 6500, "hallHp": 160},
 "sub": {"lvl": 0.10, "bars": [[0, 30]]},
 "snare": {"bodyHz": 200, "pitchSemis": 12, "pitchDec": 0.35, "bodyHold": 0.05, "bodyDec": 0.1, "trHz": 200, "trPhase": 3, "trAtkMs": 10, "trDec": 0.012,
           "tailAtk": 0.1, "tailDec": 0.16, "mix": [1.0, 0.55, 0.4], "drive": 2.0, "eqLp": 3000, "hp": [80, 650], "hpSweep": 0.25, "shiftHz": -35.2,
           "verbRt": 1.6, "gateSec": 0.28, "verbLvl": 0.35, "mbMidBoost": 0.6, "mbTopDec": 0.05, "bars": [[4, 16], [18, 26], [28, 30]], "lpOut": [99, 100]},
 "kick": {"bodyHz": 55.0, "pitchOct": 2.0, "pitchTau": 0.028, "hold": 0.12, "dec": 0.1, "trHz": 300, "trPhase": 5, "trDec": 0.01, "trLvl": 0.35,
          "drive": 1.8, "eq": [[300, -4, 1.0], [100, 2, 0.9]], "bars": [[4, 16], [16, 18], [22, 26], [28, 30]], "steps": [0, 2], "extra": []},
 "tshape": {"shelfHz": 1500, "shelfDb": 7.0, "lenMs": 45, "curve": 2.0},
 "bass": {"bars": [[8, 15], [22, 26], [28, 30]], "steps": [0, 2], "dur": 1.9, "lp": 380, "fadeBars": [14, 15]},
 "levels": {"kick": 0.24, "snare": 0.15, "bass": 0.12},
 "master": {"targetLufs": -17.0, "tpCeil": -1.5, "sideHp": 150, "verbRt": 2.5, "verbMix": 0.04, "fadeInSec": 0.05, "fadeOutSec": 4.0,
            "airHz": 4000, "airDb": 6.0, "lowHz": 220, "lowDb": -2.0, "presence": [1500, 2.0, 0.8], "drive": 1.2, "drumLp": 3500}
}
json.dump(R, open("recipe.json", "w"), indent=1)
print("ok")
