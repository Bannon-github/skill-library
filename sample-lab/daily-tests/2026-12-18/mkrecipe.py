#!/usr/bin/env python3
"""Recipe generator for Centerline — Daily 3-skill test 2026-12-18.
Skills:
  1. cinematic-synth-SibQOU0hInA (sub-crossover-distorted-bass-harmonic-call-response)
  2. cinematic-synth-yd7_oy4vFXo (ambient-mid-channel-complementary-eq-unmasking)
  3. cinematic-synth-kwd59edkWwM (reverse-reverb-buildup-hp-open-wide-to-mono-narrowing)
"""
import json

R = {
    "title": "Centerline",
    "date": "2026-12-18",
    "seed": 20261218,
    "category": "pad",
    "bpm": 90,
    "beats": 4,
    "bars": 28,
    "tailSec": 3.5,
    "drumsIn": 4,
    # D minor: Dm - Bb - F - C (2 bars each)
    "harm": [
        [0, 2, "Dm"], [2, 4, "Bb"], [4, 6, "F"], [6, 8, "C"],
        [8, 10, "Dm"], [10, 12, "Bb"], [12, 14, "F"], [14, 16, "C"],
        [16, 18, "Dm"], [18, 20, "Bb"], [20, 22, "F"], [22, 24, "C"],
        [24, 26, "Dm"], [26, 28, "Dm"],
    ],
    "voicing": {
        "Dm": [50, 57, 62, 65, 69],
        "Bb": [46, 53, 58, 62, 65],
        "F":  [48, 53, 57, 60, 65],
        "C":  [48, 55, 60, 64, 67],
    },
    "roots": {"Dm": 38, "Bb": 34, "F": 41, "C": 36},
    "sections": [
        {"name": "intro",     "b": [0, 4]},
        {"name": "groove_a",  "b": [4, 12]},
        {"name": "buildup",   "b": [12, 16]},
        {"name": "wide_drop", "b": [16, 24]},
        {"name": "outro",     "b": [24, 28]},
    ],
    # Skill 1: cinematic-synth-SibQOU0hInA
    "bass": {
        "bars": [[4, 12], [16, 24]],
        "callHarmonic": 18,
        "callHarmLvl": 0.35,
        "respHarmonic": 17,
        "respHarmLvl": 0.35,
        "levelLfoDepth": 0.24,
        "levelLfoHz": 2.25,
        "noiseLvl": 0.035,
        "filtBaseHz": 320.0,
        "filtEnvHz": 2800.0,
        "filtEnvDec": 0.45,
        "chorusMix": 0.16,
        "overdriveDrive": 3.4,
        "overdriveMix": 0.92,
        "respDriveMod": 0.19,
        "eqDipHz": 200.0,
        "eqDipDb": -3.5,
        "eqDipQ": 1.2,
        "eqBoostHz": 1000.0,
        "eqBoostDb": 3.0,
        "eqBoostQ": 1.1,
        "xoverHz": 150.0,
        "topAmpDrive": 2.6,
        "topSatDrive": 1.8,
        "topLpHz": 4000.0,
        "subMix": 0.72,
        "topMix": 0.72,
    },
    # Skill 2: cinematic-synth-yd7_oy4vFXo
    "msUnmask": {
        "focalBodyHz": 500.0,
        "focalBodyDb": 2.8,
        "focalBodyQ": 1.2,
        "focalPresHz": 2000.0,
        "focalPresDb": 1.5,
        "focalPresQ": 1.4,
        "bedCutHz": 500.0,
        "bedCutDb": -4.2,
        "bedCutQ": 1.2,
        "bedSideNotchHz": 280.0,
        "bedSideNotchDb": -2.0,
        "bedSideHpHz": 150.0,
        "focalSideHpHz": 140.0,
    },
    # Skill 3: cinematic-synth-kwd59edkWwM
    "riser": {
        "startBar": 13.0,
        "endBar": 16.0,
        "reverbRt": 5.5,
        "flangerRateHz": 0.35,
        "flangerMinMs": 1.6,
        "flangerMaxMs": 4.2,
        "flangerMix": 0.38,
        "hpStartHz": 3200.0,
        "hpEndHz": 160.0,
        "widthStart": 1.65,
        "widthEnd": 0.05,
        "lvl": 0.42,
    },
    "drums": {
        "kickBars": [[4, 12], [16, 24]],
        "snareBars": [[4, 12], [16, 24]],
        "kickHz": 50.0,
        "kickPitchOct": 1.75,
        "kickPitchTau": 0.032,
        "snareBodyHz": 175.0,
        "drumLp": 3600.0,
    },
    "levels": {
        "focalPad": 0.44,
        "wideBed": 0.48,
        "bass": 0.36,
        "kick": 0.36,
        "snare": 0.26,
        "lead": 0.25,
        "riser": 0.46,
    },
    "master": {
        "verbMix": 0.08,
        "verbRt": 2.4,
        "airHz": 5500.0,
        "airDb": 2.8,
        "lowHz": 90.0,
        "lowDb": -1.5,
        "presence": [2800.0, -1.6, 0.9],
        "drive": 1.15,
        "sideHp": 130.0,
        "fadeInSec": 0.15,
        "fadeOutSec": 2.8,
        "targetLufs": -17.0,
        "tpCeil": -2.5,
    },
}

with open("recipe.json", "w") as f:
    json.dump(R, f, indent=2)
print("Wrote recipe.json")
