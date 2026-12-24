#!/usr/bin/env python3
"""Build recipe.json for 2026-12-24 — Warm Anchor (i5beLtKguRE + HyzuC0Ym9j8 + CrYj3TMIj3Q)."""
import json, os

recipe = {
    "date": "2026-12-24",
    "title": "Warm Anchor",
    "slug": "warm-anchor-2026-12-24",
    "seed": 20261224,
    "bpm": 88.0,
    "beats": 4,
    "bars": 30,
    "tailSec": 3.0,
    "drumsIn": 4,
    "category": "pad",
    "key": "D minor",
    "chords": [
        {"name": "Dm9",   "root": 38, "notes": [50, 53, 57, 60, 64]},
        {"name": "Bbmaj7","root": 34, "notes": [46, 50, 53, 57, 60]},
        {"name": "Fmaj7", "root": 41, "notes": [48, 53, 57, 60, 64]},
        {"name": "Am7",   "root": 33, "notes": [45, 52, 55, 60, 64]},
    ],
    "sections": [
        {"name": "intro",     "b": [0, 4]},
        {"name": "grooveA",   "b": [4, 12]},
        {"name": "leadIn",    "b": [12, 16]},
        {"name": "breakdown", "b": [16, 20]},
        {"name": "peak",      "b": [20, 26]},
        {"name": "outro",     "b": [26, 30]},
    ],
    "skills": [
        "cinematic-synth-i5beLtKguRE",
        "cinematic-synth-HyzuC0Ym9j8",
        "cinematic-synth-CrYj3TMIj3Q",
    ],
    "clusters": [
        "bass-design-sub-reese-808-and-layering",
        "brightness-and-air-at-the-source",
        "mix-eq-gain-staging-and-balance",
    ],
    "fmBass": {
        "op1Ratio": 0.5,
        "op2Ratio": 0.5,
        "op3Ratio": 1.0,
        "op4Ratio": 1.0,
        "op4DetuneCents": 7.0,
        "op3PhaseInvert": True,
        "op4PhaseInvert": True,
        "op2Feedback": 0.95,
        "op2Sustain": 0.38,
        "op2Index": 3.1,
        "op3Index": 1.15,
        "op4Index": 1.55,
        "op4DecaySec": 0.060,
        "op3DecaySec": 0.14,
        "op2DecaySec": 0.26,
        "velMinScale": 0.50,
        "velMaxScale": 1.30,
        "subCrossoverHz": 115.0,
        "lpHz": 2400.0,
    },
    "warmth": {
        "drive": 1.85,
        "bias": 0.26,
        "lpHz": 9200.0,
        "shelfHz": 4800.0,
        "shelfDbPad": 7.8,
        "shelfDbDrums": 1.5,
        "padMix": 0.90,
        "bassMidMix": 0.70,
        "drumMix": 0.55,
    },
    "meterCal": {
        "kickPeakDbfs": -6.0,
        "snareMlOffsetDb": -1.5,
        "kickVuTarget": -3.0,
        "kickPlusBassVuTarget": 0.0,
        "bassEarTrimDb": -0.5,
        "rhythmBusGain": 0.50,
    },
    "levels": {
        "pad": 0.55,
        "lead": 0.38,
        "arp": 0.24,
        "cello": 0.22,
    },
    "master": {
        "targetLufs": -17.0,
        "ceilingDb": -1.5,
        "monoLowHz": 165.0,
    },
}

out = os.path.join(os.path.dirname(__file__), "recipe.json")
with open(out, "w") as f:
    json.dump(recipe, f, indent=2)
print("Wrote", out)
