#!/usr/bin/env python3
"""Recipe for 2026-12-27 — Phaser Pre-Rise (peChlwCphgM + vvE2rZK130A + Ac7KGO6FXYU)."""
import json

recipe = {
    "title": "Phaser Pre-Rise",
    "date": "2026-12-27",
    "category": "pad",
    "key": "D minor",
    "bpm": 96.0,
    "beats": 4,
    "bars": 32,
    "tailSec": 3.0,
    "drumsIn": 4,
    "seed": 20261227,
    "skills": [
        "cinematic-synth-peChlwCphgM",
        "cinematic-synth-vvE2rZK130A",
        "cinematic-synth-Ac7KGO6FXYU",
    ],
    "sections": [
        {"name": "Intro (Looped Pad Only)", "b": [0, 4]},
        {"name": "Block A / Groove", "b": [4, 10]},
        {"name": "Break 1 (Pre-Rise)", "b": [10, 12]},
        {"name": "Block B / Chorus", "b": [12, 20]},
        {"name": "Break 2 (Pre-Rise)", "b": [20, 22]},
        {"name": "Block C / Climax", "b": [22, 28]},
        {"name": "Outro", "b": [28, 32]},
    ],
    "phaser": {
        "padStages": 6,
        "padCenterHz": 620.0,
        "padDepthOct": 1.1,
        "padFeedback": 0.42,
        "padRateBars": 2.0,
        "padStereoOffsetDeg": 90.0,
        "padWet": 0.55,
        "bassStages": 4,
        "bassCenterHz": 480.0,
        "bassDepthOct": 1.0,
        "bassFeedback": 0.35,
        "bassRateBars": 4.0,
        "bassDrive": 1.8,
        "bassEnvWetPeak": 0.7,
        "bassEnvDecayMs": 140.0,
        "pluckStages": 4,
        "pluckCenterHz": 700.0,
        "pluckDepthOct": 0.9,
        "pluckFeedbackBase": 0.18,
        "pluckFeedbackStepDepth": 0.42,
        "pluckFeedbackSteps": [1.0, 0.35, 0.7, 0.2, 0.9, 0.3, 0.6, 0.15, 1.0, 0.4, 0.75, 0.25, 0.85, 0.3, 0.55, 0.1],
        "pluckRateBars": 4.0,
        "pluckWet": 0.5,
        "pluckReverbRt60": 3.2,
        "pluckReverbWet": 0.45
    },
    "loop": {
        "bars": 8,
        "microFadeMs": 4.0,
        "xfadeMs": 180.0,
        "searchWindowSec": 1.2
    },
    "prerise": {
        "breaks": [
            {"startBar": 10, "endBar": 12, "nextStartBar": 12, "drumLpStartHz": 380.0, "drumLpEndHz": 5200.0, "gainDb": 2.0},
            {"startBar": 20, "endBar": 22, "nextStartBar": 22, "drumLpStartHz": 340.0, "drumLpEndHz": 5600.0, "gainDb": 2.0}
        ],
        "bassShotBars": 2,
        "padShotBars": 8,
        "padShotRt60": 6.0,
        "padShotWet": 1.0,
        "endReverbRt60": 0.9,
        "endReverbWet": 0.22
    },
    "levels": {
        "padLoop": 1.35,
        "pluck": 0.85,
        "melody": 0.95,
        "bass": 0.50,
        "kick": 0.52,
        "snare": 0.50,
        "prerise": 0.85
    },
    "master": {
        "targetLufs": -16.9,
        "ceilingDb": -1.5,
        "monoLowHz": 120.0
    }
}

with open("recipe.json", "w") as f:
    json.dump(recipe, f, indent=2)
print("Wrote recipe.json")
