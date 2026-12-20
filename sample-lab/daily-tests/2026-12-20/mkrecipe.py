#!/usr/bin/env python3
"""Generate recipe.json for 2026-12-20 — Amber Split (iter 2)."""
import json

recipe = {
    "date": "2026-12-20",
    "title": "Amber Split",
    "slug": "amber-split-2026-12-20",
    "category": "pad",
    "key": "D minor",
    "bpm": 90,
    "beats": 4,
    "bars": 28,
    "tailSec": 1.6,
    "drumsIn": 4,
    "skills": [
        "cinematic-synth-rK-LuD36vJQ",
        "cinematic-synth-lORu0zmSKzc",
        "cinematic-synth-SSmkACHd67E",
    ],
    "clusters": [
        "drum-groove-programming-swing-and-ghosts",
        "stereo-width-haas-midside-mono-safe",
        "arrangement-loop-to-song-build-drop",
    ],
    "chords": [
        {"b": [0, 2], "root": 38, "notes": [50, 57, 62, 65, 69, 74]},   # Dm
        {"b": [2, 4], "root": 34, "notes": [46, 53, 58, 62, 65, 70]},   # Bb
        {"b": [4, 6], "root": 38, "notes": [50, 57, 62, 65, 69, 74]},   # Dm
        {"b": [6, 8], "root": 34, "notes": [46, 53, 58, 62, 65, 70]},   # Bb
        {"b": [8, 10], "root": 41, "notes": [53, 57, 60, 65, 69, 72]},  # F
        {"b": [10, 12], "root": 36, "notes": [48, 55, 60, 64, 67, 72]}, # C
        {"b": [12, 14], "root": 38, "notes": [50, 57, 62, 65, 69, 74]}, # Dm (breakdown)
        {"b": [14, 16], "root": 34, "notes": [46, 53, 58, 62, 65, 70]}, # Bb (freeze build)
        {"b": [16, 18], "root": 38, "notes": [50, 57, 62, 65, 69, 74]}, # Dm (drop 1)
        {"b": [18, 20], "root": 34, "notes": [46, 53, 58, 62, 65, 70]}, # Bb
        {"b": [20, 22], "root": 41, "notes": [53, 57, 60, 65, 69, 72]}, # F (drop 2 mute)
        {"b": [22, 24], "root": 36, "notes": [48, 55, 60, 64, 67, 72]}, # C (drop 2 return)
        {"b": [24, 26], "root": 34, "notes": [46, 53, 58, 62, 65, 70]}, # Bb (outro)
        {"b": [26, 28], "root": 38, "notes": [50, 57, 62, 65, 69, 74]}, # Dm
    ],
    "sections": [
        {"name": "intro", "b": [0, 4]},
        {"name": "verse_filtered", "b": [4, 12]},
        {"name": "breakdown_freeze", "b": [12, 16]},
        {"name": "drop1", "b": [16, 20]},
        {"name": "drop2_alt", "b": [20, 24]},
        {"name": "outro", "b": [24, 28]},
    ],
    "msRack": {
        "sideHpHz": 220.0,
        "sideSatDrive": 1.85,
        "sideLpHz": 11000.0,
        "sideGainDb": 0.6,
        "compEqHz": 1000.0,
        "compEqQ": 1.0,
        "compEqDb": 1.8,
    },
    "drums": {
        "kickLpHz": 2200.0,
        "verseHpHz": 145.0,
        "verseLpHz": 950.0,
        "chorusHpHz": 32.0,
        "chorusLpHz": 16000.0,
        "snareDelayWet": 0.38,
        "snareDelayFb": 0.30,
        "snareChamberRt": 0.36,
        "snareChamberWet": 0.48,
        "busVerbRt": 1.5,
        "busVerbLpHz": 1800.0,
        "busVerbSend": 0.40,
    },
    "arrangement": {
        "freezeStartBar": 14.5,
        "freezeEndBar": 16.0,
        "postLimiterDipDb": -1.5,
        "dipStartBar": 14.5,
        "dipEndBar": 16.0,
        "impactBar": 16.0,
        "impactGain": 0.14,
    },
    "levels": {
        "pad": 0.56,
        "bass": 0.21,
        "drums": 0.30,
        "pluck": 0.22,
        "lead": 0.26,
        "freeze": 0.28,
        "impact": 0.14,
    },
    "master": {
        "verbMix": 0.10,
        "verbRt": 1.9,
        "airHz": 4200.0,
        "airDb": 4.2,
        "lowHz": 100.0,
        "lowDb": -1.5,
        "presence": [2600.0, 0.9, 1.2],
        "drive": 1.25,
        "sideHp": 165.0,
        "fadeInSec": 0.06,
        "fadeOutSec": 2.4,
        "targetLufs": -17.0,
        "tpCeil": -1.8,
    },
}

with open("recipe.json", "w") as f:
    json.dump(recipe, f, indent=2)
print("wrote recipe.json")
