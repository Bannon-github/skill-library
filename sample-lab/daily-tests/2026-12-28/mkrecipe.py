#!/usr/bin/env python3
"""Recipe for 2026-12-28 — Animated Loop Blueprint (C9XS3gjkhVU + UwkOSag2-z0 + uUOXzvOa7po)."""
import json

recipe = {
    "title": "Animated Loop Blueprint",
    "date": "2026-12-28",
    "category": "pad",
    "key": "A minor",
    "bpm": 90.0,
    "beats": 4,
    "bars": 32,
    "tailSec": 3.0,
    "drumsIn": 4,
    "seed": 20261228,
    "skills": [
        "cinematic-synth-C9XS3gjkhVU",
        "cinematic-synth-UwkOSag2-z0",
        "cinematic-synth-uUOXzvOa7po",
    ],
    "brief": "Warm cinematic ambient-hybrid in A minor, ~88 s; mood: calm, slowly opening; main sounds: animated wavetable pad loop, dark soundscape, stretched warm bass, soft mid-register lead, restrained sequence, sparse ear candy, early soft drums.",
    "dummyRoleMap": {
        "soundscape": [[0, 32]],
        "pad": [[0, 32]],
        "bass": [[4, 30]],
        "drums": [[4, 10], [12, 18], [18, 24], [26, 29]],
        "sequence": [[10, 18], [18, 24], [27, 31]],
        "lead": [[12, 18], [18, 24]],
        "earCandy": [[14, 15], [19, 20], [22, 23], [29, 30]]
    },
    "sections": [
        {"name": "Atmosphere (looped animated pad + soundscape)", "b": [0, 4]},
        {"name": "Bass enters (+ drums bar 4)", "b": [4, 10]},
        {"name": "Sparse lead + sequence", "b": [10, 18]},
        {"name": "Peak (not overcrowded)", "b": [18, 24]},
        {"name": "Exit (lead gone, sequence softens)", "b": [24, 32]},
    ],
    "wtpad": {
        "lfoBars": 4.0,
        "posDepth": 0.32,
        "posCenter": 0.45,
        "lfoAttackSec": 6.0,
        "panBase": 0.55,
        "panDepth": 0.35,
        "hpSetHz": 170.0,
        "hpPeakHz": 520.0,
        "hpSlopeSec": 1.5,
        "hpReleaseSec": 1.2,
        "noiseUnisonLevel": 0.06,
        "noiseBandHz": [2500.0, 7500.0],
        "noiseFadeSec": 4.0,
        "sawMaxHz": 12000.0
    },
    "loop": {
        "bars": 8,
        "renderExtraBars": 0.35,
        "overlapMs": 400.0,
        "attackBars": 2.0,
        "sourceAttackSec": 0.06,
        "attackFadeSec": 0.06,
        "chorusRateHz": 0.37,
        "chorusDepthMs": 2.2,
        "chorusBaseMs": 14.0,
        "chorusWet": 0.28,
        "noiseTexRateHz": 0.071,
        "noiseTexLevel": 0.035,
        "delayBeats": 1.5,
        "delayFb": 0.28,
        "delayWet": 0.14,
        "reverbRt60": 3.0,
        "reverbWet": 0.26,
        "compRatio": 2.0,
        "eqDipHz": 250.0,
        "eqDipDb": -1.5
    },
    "blueprint": {
        "soundscapeLpHz": 420.0,
        "bassLpHz": 520.0,
        "bassLfoBars": 8.0,
        "bassLfoDepthOct": 0.35,
        "bassVoices": 2,
        "bassUnisonCents": 6.0,
        "bassAttackSec": 0.6,
        "bassReleaseSec": 1.8,
        "seqLfoBars": 4.0,
        "sharedReverbRt60": 3.4,
        "sharedReverbWet": 0.30
    },
    "levels": {
        "padLoop": 1.35,
        "soundscape": 0.42,
        "bass": 0.55,
        "kick": 0.50,
        "snare": 0.42,
        "sequence": 0.45,
        "lead": 0.70,
        "earCandy": 0.35
    },
    "master": {
        "targetLufs": -16.9,
        "ceilingDb": -1.5,
        "monoLowHz": 120.0,
        "monoSideBelowHz": 160.0
    }
}

with open("recipe.json", "w") as f:
    json.dump(recipe, f, indent=2)
print("Wrote recipe.json")
